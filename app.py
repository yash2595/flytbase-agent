#!/usr/bin/env python3
"""FlytBase Patrol Intelligence — truly dynamic, not pre-fed.

Starts EMPTY. Everything in the index comes from the user:
image / video / text / CSV / JSON uploads, free-text observations,
structured frames, or their own rules. A clearly-labelled sample
patrol exists only behind an explicit button.

Perception: Gemini vision when GEMINI_API_KEY is in private .env;
otherwise an honest generic parser (metadata, colours, text) that
never invents objects — uncertain frames go to human review.
Stdlib + Pillow/ffmpeg when available. python3 app.py -> :8010
"""
import base64, csv, io, json, os, re, subprocess, tempfile, time, urllib.request
from collections import Counter, defaultdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).parent
def load_env():
    p = ROOT / ".env"
    if p.exists():
        for line in p.read_text().splitlines():
            if "=" in line and not line.strip().startswith("#"):
                k, v = line.split("=", 1); os.environ.setdefault(k.strip(), v.strip())
load_env()
GEMINI_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite").strip()
MAX_UPLOAD = 25 * 1024 * 1024

# Optional sample — ONLY loaded when user clicks "Load sample patrol".
SAMPLE = [
 ("00:01","Main Gate",[("person","unknown person",.93)],"person standing near main gate",39,31),
 ("00:03","Main Gate",[("person","unknown person",.92)],"same person still near main gate",39,29),
 ("00:05","Main Gate",[("person","unknown person",.94)],"same person still near main gate, 4 minutes",38,27),
 ("08:15","Garage",[("vehicle","blue Ford F150 truck",.94)],"truck parked near garage",38,91),
 ("12:00","Garage",[("vehicle","blue Ford F150 truck",.95)],"truck at garage",37,70),
 ("19:10","Garage",[("vehicle","unknown motorcycle",.88)],"motorcycle entered restricted garage zone",36,55),
 ("21:05","Warehouse",[("object","unattended bag",.61)],"possible unattended bag, low confidence",44,47),
]
OBJ_WORDS = {
 "person":["person","man","woman","worker","guard","visitor","intruder","aadmi","child","people"],
 "vehicle":["car","truck","suv","motorcycle","bike","van","vehicle","pickup","hatchback","bus","auto","tractor"],
 "animal":["dog","cat","cow","animal","horse","goat"],
 "object":["bag","box","package","ladder","tool","fire","smoke","drone","forklift"],
}
STOP = set("the a an at in on of to and or was were is are what who when where how many much did do does "
           "kya kaun kab kahan kitni kitne tha thi the mein me par se hai hain gaya gayi aaya".split())

class Store:
    def __init__(self): self.clear()
    def clear(self):
        self.frames=[]; self.custom_rules=[]; self.acked=set(); self.review_done={}; self.seq=0; self.mode="empty"
    def add_frame(self,time,zone,objects,activity,alt=40,battery=80,source="user",thumb=None,meta=None):
        self.seq+=1; objs=[]
        for o in objects or []:
            if isinstance(o,dict):
                objs.append({"label":str(o.get("label","object")),"detail":str(o.get("detail","")),
                             "confidence":max(0,min(1,float(o.get("confidence",.9))))})
            else:
                objs.append({"label":o[0],"detail":o[1],"confidence":float(o[2])})
        f={"id":f"F-{self.seq:03d}","time":str(time or "12:00"),"zone":str(zone or "Unassigned"),
           "objects":objs,"activity":str(activity or ""),"source":source,
           "telemetry":{"alt":alt,"battery":battery},"thumb":thumb,"meta":meta or {}}
        f["search_text"]=(f["time"]+" "+f["zone"]+" "+f["activity"]+" "+
            " ".join(o["label"]+" "+o["detail"] for o in objs)+" "+source).lower()
        self.frames.append(f); return f
S=Store()

def minutes(t):
    try: h,m=map(int,str(t).split(":")[:2]); return h*60+m
    except Exception: return 0
def in_window(t,a,b):
    x,a,b=minutes(t),minutes(a),minutes(b)
    return a<=x<=b if a<=b else x>=a or x<=b

# ---------- generic perception ----------
def parse_text_observation(text, zone_hint="", time_hint=""):
    low=text.lower()
    m=re.search(r"\b([01]?\d|2[0-3]):([0-5]\d)\b",text)
    time=time_hint or (f"{int(m.group(1)):02d}:{m.group(2)}" if m else "12:00")
    zone=zone_hint
    if not zone:
        m2=re.search(r"\b(?:at|near|in|zone[: ])\s+([A-Za-z][A-Za-z ]{2,24}?)(?:[,.\d]|$)",text)
        zone=(m2.group(1).strip().title() if m2 else "Unassigned")
    cm=re.search(r"(\d{2,3})\s*%",text); conf=min(.99,int(cm.group(1))/100) if cm else .9
    objs=[]
    for label,words in OBJ_WORDS.items():
        for w in words:
            if re.search(r"\b"+re.escape(w)+r"\b",low):
                i=low.find(w); objs.append((label,text[max(0,i-28):i+len(w)+18].strip(" ,."),conf)); break
    if not objs: objs=[("observation",text[:70],conf)]
    bat=re.search(r"battery\D*(\d{1,3})",low); alt=re.search(r"altitude\D*(\d{1,3})",low)
    return S.add_frame(time,zone,objs,text,alt=int(alt.group(1)) if alt else 40,
                       battery=int(bat.group(1)) if bat else 80,source="your observation")

def gemini_vision(data_b64,mime,note=""):
    if not GEMINI_KEY: return None
    prompt=("You are drone patrol perception. Return ONLY JSON: "
      '{"objects":[{"label":"person|vehicle|animal|object","detail":"specific description","confidence":0.0}],'
      '"activity":"one factual sentence","zone_guess":"short place name or empty"}. '
      "Only report what is actually visible. Low confidence if unsure. "+note)
    body=json.dumps({"contents":[{"parts":[{"text":prompt},
      {"inline_data":{"mime_type":mime,"data":data_b64}}]}],
      "generationConfig":{"responseMimeType":"application/json"}}).encode()
    req=urllib.request.Request(
      f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent",
      data=body,headers={"Content-Type":"application/json","x-goog-api-key":GEMINI_KEY})
    for attempt in range(3):  # Gemini 503 high-demand is transient
        try:
            with urllib.request.urlopen(req,timeout=45) as r: d=json.load(r)
            txt=d["candidates"][0]["content"]["parts"][0]["text"]
            out=json.loads(txt[txt.find("{"):txt.rfind("}")+1])
            if isinstance(out.get("objects"),list): return out
        except Exception:
            if attempt<2: time.sleep(2+attempt*2)
    return None

def image_fallback(raw,filename,note):
    meta={"filename":filename,"bytes":len(raw)}; thumb=None; detail="visual frame — perception not configured"
    try:
        from PIL import Image
        im=Image.open(io.BytesIO(raw)).convert("RGB"); meta["size"]=f"{im.width}×{im.height}"
        small=im.copy(); small.thumbnail((320,320))
        buf=io.BytesIO(); small.save(buf,"JPEG",quality=72)
        thumb="data:image/jpeg;base64,"+base64.b64encode(buf.getvalue()).decode()
        px=list(im.resize((40,40)).getdata())
        avg=tuple(sum(c[i] for c in px)//len(px) for i in range(3))
        meta["avg_colour"]=f"rgb{avg}"; meta["brightness"]=round(sum(avg)/3/255,2)
        detail=f"image {meta['size']}, avg colour rgb{avg} — held for review (no vision key)"
    except Exception as e:
        meta["parse_error"]=str(e)[:80]
    return thumb,meta,detail

def ingest_image(raw,mime,filename,zone,time,note):
    b64=base64.b64encode(raw).decode()
    thumb,meta,detail=image_fallback(raw,filename,note)
    vis=gemini_vision(b64,mime,note)
    if vis:
        return S.add_frame(time,zone or vis.get("zone_guess") or "Unassigned",vis["objects"],
            vis.get("activity") or note or filename,source=f"upload · {filename} · Gemini vision",
            thumb=thumb,meta=meta)
    return S.add_frame(time,zone or "Unassigned",
        [("visual",detail,.5)],note or f"Uploaded image {filename}",
        source=f"upload · {filename} · generic parser",thumb=thumb,meta=meta)

def ingest_video(raw,mime,filename,zone,time,note):
    frames=[]
    with tempfile.TemporaryDirectory() as td:
        src=Path(td)/("in"+Path(filename).suffix or ".mp4"); src.write_bytes(raw)
        # duration + up to 6 evenly spaced frames via ffmpeg
        dur=0
        try:
            out=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration",
                "-of","csv=p=0",str(src)],capture_output=True,text=True,timeout=20)
            dur=float(out.stdout.strip() or 0)
        except Exception: pass
        stamps=[dur*f for f in (0,.2,.4,.6,.8,.95)] if dur>1 else [0]
        for i,ts in enumerate(stamps):
            jpg=Path(td)/f"f{i}.jpg"
            try:
                subprocess.run(["ffmpeg","-y","-ss",str(ts),"-i",str(src),"-frames:v","1",
                    "-vf","scale=480:-1",str(jpg)],capture_output=True,timeout=30)
            except Exception: pass
            if jpg.exists() and jpg.stat().st_size>0:
                f=ingest_image(jpg.read_bytes(),"image/jpeg",f"{filename} @{int(ts)}s",zone,time,
                               note or f"Video frame at {int(ts)}s of {filename}")
                f["meta"]["video_seconds"]=round(ts,1); frames.append(f)
    if not frames:  # honest fallback, never invent
        frames.append(S.add_frame(time,zone or "Unassigned",
            [("visual",f"video {filename} ({len(raw)} bytes) — frame extraction unavailable",.5)],
            note or f"Uploaded video {filename}",source=f"upload · {filename} · generic parser",
            meta={"filename":filename,"bytes":len(raw)}))
    return frames

def ingest_text(raw,filename,zone,time,note):
    text=raw.decode("utf-8","ignore").strip(); made=[]
    if filename.lower().endswith(".json") or text.startswith(("[","{")):
        try:
            data=json.loads(text); rows=data if isinstance(data,list) else [data]
            for r in rows:
                if isinstance(r,dict):
                    made.append(S.add_frame(r.get("time",time),r.get("zone",zone or "Unassigned"),
                      r.get("objects") or [(r.get("label","observation"),r.get("detail",""),float(r.get("confidence",.9)))],
                      r.get("activity") or r.get("note") or json.dumps(r)[:160],
                      source=f"upload · {filename}"))
                else: made.append(parse_text_observation(str(r),zone,time))
            return made
        except Exception: pass
    if filename.lower().endswith(".csv") or ("," in text.splitlines()[0] and "time" in text.splitlines()[0].lower()):
        try:
            for row in csv.DictReader(io.StringIO(text)):
                made.append(S.add_frame(row.get("time",time),row.get("zone",zone or "Unassigned"),
                  [(row.get("label","observation"),row.get("detail",""),float(row.get("confidence",.9) or .9))],
                  row.get("activity",""),source=f"upload · {filename}"))
            if made: return made
        except Exception: pass
    for line in [l.strip() for l in text.splitlines() if l.strip()][:200]:
        made.append(parse_text_observation(line,zone,time))
    return made

def ingest_upload(d):
    raw=base64.b64decode(d.get("data_b64",""))
    if len(raw)>MAX_UPLOAD: raise ValueError("File too large (25 MB max)")
    if not raw: raise ValueError("Empty file")
    name=d.get("filename","upload"); mime=d.get("mime","application/octet-stream")
    zone=d.get("zone",""); time=d.get("time","12:00"); note=d.get("note","")
    if mime.startswith("image/"): return [ingest_image(raw,mime,name,zone,time,note)]
    if mime.startswith("video/"): return ingest_video(raw,mime,name,zone,time,note)
    return ingest_text(raw,name,zone,time,note)

# ---------- rules on user data only ----------
def run_rules():
    frames,alerts,review=S.frames,[],[]
    for f in frames:
        for o in f["objects"]:
            if o["confidence"]<.75 and f["id"] not in S.review_done:
                review.append({"frame":f["id"],"time":f["time"],"zone":f["zone"],
                  "detail":o["detail"],"confidence":o["confidence"],
                  "why":"Confidence below 75% — human review, no alert raised."})
    def add(sev,rule,title,fs,why):
        aid=f"A-{len(alerts)+1}"
        alerts.append({"id":aid,"severity":sev,"rule":rule,"title":title,
          "frames":[f["id"] for f in fs],"time":fs[0]["time"]+("–"+fs[-1]["time"] if len(fs)>1 else ""),
          "zone":fs[-1]["zone"],"why":why,"telemetry":fs[-1]["telemetry"],
          "status":"acknowledged" if aid in S.acked else "open"})
    groups=defaultdict(list)
    for f in frames:
        if minutes(f["time"])<300 and any(o["label"]=="person" and o["confidence"]>=.75 for o in f["objects"]):
            groups[f["zone"]].append(f)
    for zone,fs in groups.items():
        fs=sorted(fs,key=lambda f:minutes(f["time"]))
        if len(fs)>=2 and minutes(fs[-1]["time"])-minutes(fs[0]["time"])>3:
            add("HIGH","R1 Night loitering",f"Person loitering at {zone} at night",fs,
              f"Person in {len(fs)} frames over {minutes(fs[-1]['time'])-minutes(fs[0]['time'])} min, 00:00–05:00. One episode, no spam.")
    for f in frames:
        if "restricted" in f["activity"].lower():
            add("MEDIUM","R2 Restricted entry",f"Restricted entry at {f['zone']}",[f],f"{f['id']} {f['time']}: {f['activity']}")
    seen=defaultdict(list)
    for f in frames:
        for o in f["objects"]:
            if o["label"]=="vehicle" and "unknown" in o["detail"].lower(): seen[o["detail"].lower()].append(f)
    for detail,fs in seen.items():
        if len(fs)>=2:
            add("MEDIUM","R3 Repeat unknown vehicle",f"Repeat unknown vehicle: {detail}",fs,
              f"Entered {len(fs)} times ({', '.join(f['id']+' '+f['time'] for f in fs)}).")
    for f in frames:
        if "dock" in f["zone"].lower() and minutes(f["time"])<360 and \
           any(o["label"]=="person" and o["confidence"]>=.75 for o in f["objects"]):
            add("HIGH","R4 Dock tamper","Person near drone dock at night",[f],f"{f['id']} {f['time']}: {f['activity']}")
    for f in frames:
        if "telemetry anomaly" in f["activity"].lower() or f["telemetry"]["battery"]<20:
            add("SAFETY","R5 Telemetry","Drone telemetry anomaly",[f],
              f"{f['id']} {f['time']}: {f['activity']} Battery {f['telemetry']['battery']}%.")
    for r in S.custom_rules:
        fs=[f for f in frames if (not r.get("zone") or f["zone"].lower()==r["zone"].lower())
            and in_window(f["time"],r.get("from","00:00"),r.get("to","23:59"))
            and any(r.get("object","").lower() in (o["label"]+" "+o["detail"]+" "+f["activity"]).lower()
                    and o["confidence"]>=.75 for o in f["objects"])]
        if fs and len(fs)>=int(r.get("min_count",1)):
            add(r.get("severity","MEDIUM"),"Your rule",r.get("name","Custom rule matched"),fs,
              f"Matched {len(fs)} frame(s): {', '.join(f['id']+' '+f['time']+' '+f['zone'] for f in fs)}.")
    return alerts,review

# ---------- grounded Q&A over user data ----------
def retrieve(q):
    terms=[t for t in re.findall(r"[a-z0-9]+",q.lower()) if t not in STOP and len(t)>2]
    scored=[]
    for f in S.frames:
        score=sum(2 if t in f["search_text"] else 0 for t in terms)
        if score: scored.append((score,f))
    return [f for _,f in sorted(scored,key=lambda x:-x[0])[:8]]

def grounded_answer(q):
    if not S.frames:
        return {"answer":"The index is empty — upload an image, video, text, CSV or JSON, or add an observation first. I answer only from your data.",
                "citations":[],"method":"empty index"}
    low=q.lower(); hits=retrieve(q)
    if any(w in low for w in ["summary","overview","objects were","kya kya","sab kuch","daily"]):
        objs=Counter(o["detail"] for f in S.frames for o in f["objects"])
        alerts,review=run_rules()
        return {"answer":f"{len(S.frames)} frame(s) indexed from your input. Seen: "+
                ("; ".join(f"{k} ×{v}" for k,v in objs.most_common(10)) or "nothing labelled yet")+
                f". {len(alerts)} alert(s), {len(review)} awaiting review.",
                "citations":[f["id"] for f in S.frames[:8]],"method":"grounded index"}
    if not hits:
        return {"answer":"No matching frame in your data — I will not guess. Try a zone, object or time you actually added.",
                "citations":[],"method":"grounded index (no match)"}
    lines=[f"{f['id']} {f['time']} {f['zone']}: {f['activity']} "
           f"[{', '.join(o['detail']+' '+str(round(o['confidence']*100))+'%' for o in f['objects']) or 'no object'}]"
           for f in hits]
    prefix=f"Found {len(hits)} matching frame(s). " if any(w in low for w in ["kitni","how many","count","baar"]) else ""
    return {"answer":prefix+" ".join(lines),"citations":[f["id"] for f in hits],"method":"grounded index"}

def gemini_answer(q,hits):
    if not GEMINI_KEY or not hits: return None
    ctx="\n".join(f"{f['id']} {f['time']} {f['zone']}: {f['activity']} objects={f['objects']}" for f in hits)
    body=json.dumps({"contents":[{"parts":[{"text":
      "Answer ONLY from these patrol frames in one or two full sentences, "
      "include the relevant time, zone and what happened, and cite frame IDs like F-001. "
      "Never reply with only a frame ID. Say not in index if absent. "
      f"Question: {q}\nFrames:\n{ctx}"}]}]}).encode()
    req=urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent",
      data=body,headers={"Content-Type":"application/json","x-goog-api-key":GEMINI_KEY})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req,timeout=25) as r: d=json.load(r)
            text=d["candidates"][0]["content"]["parts"][0]["text"].strip()
            if text and any(f["id"] in text for f in hits):
                return {"answer":text,"citations":[f["id"] for f in hits],"method":"gemini grounded"}
        except Exception:
            if attempt<2: time.sleep(2+attempt*2)
    return None

def state():
    alerts,review=run_rules()
    return {"frames":S.frames,"alerts":alerts,"review":review,"custom_rules":S.custom_rules,
      "mode":S.mode,"gemini_configured":bool(GEMINI_KEY),
      "stats":{"frames":len(S.frames),"alerts":len(alerts),
        "high":sum(1 for a in alerts if a["severity"]=="HIGH"),"review":len(review),
        "zones":len(set(f["zone"] for f in S.frames))}}

class H(BaseHTTPRequestHandler):
    def log_message(self,*a): pass
    def send_json(self,obj,code=200):
        b=json.dumps(obj).encode(); self.send_response(code)
        self.send_header("Content-Type","application/json"); self.send_header("Content-Length",str(len(b)))
        self.end_headers(); self.wfile.write(b)
    def body(self):
        n=int(self.headers.get("Content-Length",0)); return json.loads(self.rfile.read(n) or b"{}")
    def do_GET(self):
        if self.path=="/api/health":
            return self.send_json({"ok":True,"frames":len(S.frames),"mode":S.mode,
                                   "gemini_configured":bool(GEMINI_KEY)})
        if self.path=="/api/state": return self.send_json(state())
        if self.path in ("/","/index.html"):
            b=(ROOT/"index.html").read_bytes(); self.send_response(200)
            self.send_header("Content-Type","text/html"); self.send_header("Content-Length",str(len(b)))
            self.end_headers(); self.wfile.write(b); return
        self.send_json({"error":"not found"},404)
    def do_POST(self):
        try:
            d=self.body()
            if self.path=="/api/ask":
                q=d.get("question",""); return self.send_json(gemini_answer(q,retrieve(q)) or grounded_answer(q))
            if self.path=="/api/upload":
                made=ingest_upload(d); S.mode="your data"
                return self.send_json({"added":[f["id"] for f in made],"state":state()})
            if self.path=="/api/observe":
                f=parse_text_observation(d["text"],d.get("zone",""),d.get("time","")); S.mode="your data"
                return self.send_json({"added":[f["id"]],"state":state()})
            if self.path=="/api/frame":
                c=float(d.get("confidence",90)); c=c/100 if c>1 else c
                f=S.add_frame(d.get("time","12:00"),d.get("zone","Unassigned"),
                  [(d.get("label","object"),d.get("detail",""),c)],d.get("activity",""),
                  int(d.get("alt",40)),int(d.get("battery",80)),source="your frame")
                S.mode="your data"; return self.send_json({"added":[f["id"]],"state":state()})
            if self.path=="/api/rule":
                S.custom_rules.append(d); return self.send_json({"state":state()})
            if self.path=="/api/sample":  # explicit opt-in only
                for t,z,objs,act,alt,bat in SAMPLE:
                    S.add_frame(t,z,objs,act,alt,bat,source="optional sample patrol")
                S.mode="sample"; return self.send_json({"state":state()})
            if self.path=="/api/clear": S.clear(); return self.send_json({"state":state()})
            if self.path=="/api/ack": S.acked.add(d["id"]); return self.send_json({"state":state()})
            if self.path=="/api/review":
                S.review_done[d["frame"]]=d.get("decision","approved"); return self.send_json({"state":state()})
            self.send_json({"error":"not found"},404)
        except Exception as e: self.send_json({"error":str(e)},400)

if __name__=="__main__":
    port=int(os.environ.get("PORT","8010"))
    print(f"FlytBase agent http://0.0.0.0:{port}  starts empty · gemini:",bool(GEMINI_KEY))
    ThreadingHTTPServer(("0.0.0.0",port),H).serve_forever()
