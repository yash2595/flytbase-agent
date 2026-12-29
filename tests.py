import base64, io, json, sys
sys.path.insert(0, "/home/hatch/workspace/flytbase-agent")
import app
from PIL import Image
ok=[]
def check(name,cond): ok.append(cond); print(("PASS" if cond else "FAIL"),name)

check("starts empty", len(app.S.frames)==0 and app.state()["stats"]["frames"]==0)
check("empty Q&A honest", "empty" in app.grounded_answer("gate par kaun tha?")["answer"])
# unseen text observation
f=app.parse_text_observation("03:12 at Zorawar Depot, unknown purple tractor entered restricted yard, confidence 91%")
check("unseen text parsed", f["zone"]=="Zorawar Depot" and any("tractor" in o["detail"] for o in f["objects"]))
alerts,_=app.run_rules(); check("restricted rule on user data", any(a["rule"].startswith("R2") for a in alerts))
# unseen image upload (generated, never seen)
buf=io.BytesIO(); Image.new("RGB",(640,400),(30,90,160)).save(buf,"JPEG")
made=app.ingest_upload({"filename":"random-roof.jpg","mime":"image/jpeg",
  "data_b64":base64.b64encode(buf.getvalue()).decode(),"zone":"Rooftop X","time":"04:10","note":"check roof"})
check("image indexed w/ thumb", made[0]["thumb"] and made[0]["meta"].get("size")=="640×400")
check("no invented objects w/o vision", app.GEMINI_KEY!="" or made[0]["objects"][0]["confidence"]<.75)
# unseen CSV + JSON
csv_data=b"time,zone,label,detail,confidence,activity\n01:05,Harbour Gate,person,unknown person,0.94,person at harbour gate\n01:12,Harbour Gate,person,unknown person,0.93,still at harbour gate\n"
app.ingest_upload({"filename":"log.csv","mime":"text/csv","data_b64":base64.b64encode(csv_data).decode(),"time":"12:00"})
alerts,_=app.run_rules(); check("loitering from user CSV", any(a["rule"].startswith("R1") for a in alerts))
app.ingest_upload({"filename":"x.json","mime":"application/json","time":"12:00",
  "data_b64":base64.b64encode(json.dumps([{"time":"22:40","zone":"Cold Storage","label":"vehicle","detail":"unknown white van","confidence":.9,"activity":"van arrived"}]).encode()).decode()})
ans=app.grounded_answer("white van kahan aaya?")
check("Q&A cites user frame", bool(ans["citations"]) and "Cold Storage" in ans["answer"])
check("unknown query refuses", "will not guess" in app.grounded_answer("submarine dikha kya?")["answer"])
# custom rule on user data
app.S.custom_rules.append({"name":"Van at cold storage","object":"van","zone":"Cold Storage","from":"00:00","to":"23:59","severity":"HIGH","min_count":1})
alerts,_=app.run_rules(); check("custom rule fires", any(a["rule"]=="Your rule" for a in alerts))
# sample only on explicit load, clear returns empty
n=len(app.S.frames)
for t,z,objs,act,alt,bat in app.SAMPLE: app.S.add_frame(t,z,objs,act,alt,bat,source="optional sample patrol")
check("sample opt-in adds", len(app.S.frames)==n+len(app.SAMPLE))
app.S.clear(); check("clear back to empty", len(app.S.frames)==0)
print(f"\n{sum(ok)}/{len(ok)} PASS"); sys.exit(0 if all(ok) else 1)
