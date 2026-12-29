# FlytBase Patrol Intelligence

**A drone patrol agent that remembers what it saw, alerts only when it matters — and shows its evidence.**

Most patrol software makes a property owner watch hours of video. This agent
watches instead: it indexes every frame by time, zone, object and confidence,
groups repeat sightings into episodes, and interrupts only when a rule fires —
with the frame, the telemetry and the reason attached. No black box.

It is **dynamic, not pre-fed**: it starts empty, with no seeded data. Whatever
the user gives it — an image, a video, a patrol log, CSV/JSON, or a typed
observation in English or Hinglish — becomes the index. Rules and Q&A run
only on that data, and answers cite the exact frames they came from.

---

## What it does

| Capability | How it works |
|---|---|
| **Remember** | Every input is indexed by time, zone, object, activity and confidence. Ask *"blue truck kitni baar aaya?"* and get cited frames, not guesses. |
| **Alert with a reason** | Each alert shows the rule that fired, the evidence frames, and drone telemetry (battery, altitude, GPS) together. |
| **Context across time** | The same person/vehicle is tracked across frames — loitering becomes **one episode alert**, never frame spam. Repeat unknown vehicles raise a pattern alert on the second entry. |
| **Honest uncertainty** | Low-confidence detections (<75%) go to a human review queue. They never raise an alert, and the agent never invents a detection. |
| **Grounded Q&A** | *"Gate par raat ko kaun tha?"* is answered only from the index, with frame IDs and timestamps. If nothing matches, it says so. |

### Alert rules

1. **Night loitering** — person near the main gate 00:00–05:00 for over 3 minutes → `HIGH`
2. **Restricted entry** — vehicle enters a restricted zone/garage with no prior entry today → `MEDIUM`
3. **Repeat pattern** — same unknown vehicle enters 2+ times in a day → `MEDIUM`
4. **Dock tamper** — person near the dock / drone tamper zone → `HIGH`
5. **Telemetry anomaly** — altitude drop, GPS jump or low battery during patrol → `SAFETY`
6. **Your own rules** — object + zone + time window + severity, evaluated live against your data

A known vehicle entering normally in daytime is logged silently — no alert.

---

## Any input, handled

- **Image** → thumbnail + metadata indexed. With a Gemini key, vision returns
  real objects, activity and confidence. Without one, an honest generic
  parser records size/colour and holds the frame for human review.
- **Video** → ffmpeg extracts up to 6 frames across the clip; each frame goes
  through the same perception path.
- **Text / patrol log** → each line parsed for time, place, objects, confidence.
- **CSV / JSON** → rows/objects indexed as frames.
- **Typed observation** → *"03:12 at Zorawar Depot, unknown purple tractor
  entered restricted yard, confidence 91%"* just works — parsed, indexed,
  rules re-run instantly.

An optional sample patrol sits behind a clearly labelled button; it is never
loaded by default. **Clear everything** returns the system to empty.

---

## Run it

```bash
python3 app.py        # http://localhost:8010 — Python stdlib only, no installs
python3 tests.py      # 12/12, all on random unseen inputs
```

### Gemini (optional, recommended)

```bash
cp .env.example .env  # then put your key in .env — it is git-ignored, never commit it
```

With a key: Gemini vision perception on uploads + grounded Q&A over retrieved
frames, with citation validation. Without: generic parser + review queue.
Both modes are fully working; the key only upgrades perception.

---

## Architecture

```mermaid
flowchart LR
    A[Image / video / log / CSV / JSON / typed note] --> B[Ingest<br/>timestamp · zone]
    B --> C[Perception<br/>Gemini vision or honest parser]
    C --> D[Event builder<br/>dedupe into episodes]
    D --> E[(Index<br/>frames · events · alerts)]
    E --> F[Rules engine<br/>5 built-in + yours]
    E --> G[Agent Q&A<br/>cited answers only]
    F --> H[Dashboard<br/>evidence · why · review]
    G --> H
```

**Scale path:** frame sampling + change detection first, VLM only on changed
frames; queue workers per dock; object storage for frames, database only for
metadata (Postgres + pgvector for semantic search).

## Proof

`python3 tests.py` — **12/12 pass**, every case on random unseen inputs:
empty start, unseen text/CSV/JSON, a generated image, custom rule, loitering
from user CSV, cited Q&A, unknown-query refusal, sample opt-in, clear-to-empty.
Video path verified separately: an unseen clip → 6 extracted frames with
thumbnails. Live Gemini vision verified on a random scene (house / red car /
person correctly identified with confidence).

## Honest limits

- No vision key = no object detection on raw pixels, by design — those frames
  wait in the review queue instead of being guessed at.
- In-memory store in this prototype; production would use Postgres + object
  storage + per-dock queues, as above.
- Simulated telemetry; a real deployment would ingest RTSP + MAVLink from the dock.

## Project structure

```
app.py                  # server, perception, rules engine, Q&A (stdlib only)
index.html              # ops dashboard — evidence, alerts-with-why, ask, review
tests.py                # 12 unseen-input tests
REPORT-DRAFT.md         # assignment report: approach, testing, AI usage, limits
REQUIREMENTS-AUDIT.md   # requirement-by-requirement checklist
.env.example            # copy to .env and add your Gemini key (never commit .env)
```

---

Built by [Yash Mishra](https://github.com/yash2595) — AI + Full-Stack developer.
Portfolio: https://yash2595.github.io/Portfolio/
