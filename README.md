<div align="center">

# 🛰️ FlytBase Patrol Intelligence

### A drone patrol agent that remembers what it saw, alerts only when it matters — and shows its evidence.

**No pre-fed data. No black box. No guessing.**

[![Live Demo](https://img.shields.io/badge/▶_Live_Demo-flytbase--agent.onrender.com-16a34a?style=for-the-badge)](https://flytbase-agent.onrender.com/)
[![Demo Video](https://img.shields.io/badge/🎬_Demo_Video-watch_here-7c3aed?style=for-the-badge)](https://youtu.be/XkKjHQa80WQ)
[![Tests](https://img.shields.io/badge/Tests-12%2F12_passing-16a34a?style=for-the-badge)](#testing)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](#technology-stack)
[![Gemini](https://img.shields.io/badge/Gemini-Vision_%2B_Grounded_Q%26A-4285F4?style=for-the-badge&logo=google&logoColor=white)](#perception-and-grounded-answers)
[![Render](https://img.shields.io/badge/Deployed_on-Render-46E3B7?style=for-the-badge&logo=render&logoColor=black)](#deployment)

[Live application](https://flytbase-agent.onrender.com/) ·
[Health check](https://flytbase-agent.onrender.com/api/health) ·
[Demo video](https://youtu.be/XkKjHQa80WQ) ·
[Architecture](#architecture) ·
[API](#api-reference) ·
[Run locally](#getting-started)

Built by **[Yash Mishra](https://github.com/yash2595)** — AI + Full-Stack Developer ·
[Portfolio](https://yash2595.github.io/Portfolio/)

</div>

> **Live-link note:** the demo runs on Render's free tier. After inactivity the instance sleeps, so the first request may take up to a minute to wake. Every request after that is fast.

---

![FlytBase operations dashboard with alerts, evidence frames and grounded answers](assets/06-final-dashboard.svg)

<div align="center"><sub>The operations dashboard after a real session: site plan from the user's own zones, evidence frames, and alerts that each carry their reason.</sub></div>

## Why this exists

Property owners do not want to watch hours of drone patrol video. They want to be interrupted **only when something matters** — and they want **proof** when it does.

FlytBase Patrol Intelligence is an agentic layer over patrol footage. It indexes every frame by time, zone, object, activity and confidence; groups repeat sightings of the same person or vehicle into a single episode; applies alert rules; and answers questions strictly from the evidence it holds, citing the exact frames behind every answer.

| Principle | What it means in practice |
|---|---|
| **Dynamic, not pre-fed** | The index starts empty. Whatever the user provides — image, video, patrol log, CSV/JSON, or a typed observation in English or Hinglish — becomes the data. Rules and questions run only on that data. |
| **No black box** | Every alert carries the rule that fired, evidence frames, time window, zone and drone telemetry. Every answer cites frame IDs such as `F-001`. |
| **Honest uncertainty** | Detections below 75% confidence never raise an alert. They wait in a human review queue. If a question matches nothing, the agent says so instead of guessing. |

## Demo video

🎬 **Watch the walkthrough:** [https://youtu.be/XkKjHQa80WQ](https://youtu.be/XkKjHQa80WQ)

A 7-minute narrated demo: empty dashboard → upload and vision → one `HIGH` alert from three sightings → grounded Hinglish Q&A → a question it honestly refuses → custom rule → review queue → daily summary → architecture → tests.

## Walkthrough — one real session

### 1. It starts empty

Nothing is seeded. No sample data, no fixed answers — the first thing on screen is an honest empty state.

![Empty dashboard at first load](assets/01-empty-dashboard.svg)

### 2. You give it something to see

Drop an image, a video, a log — or just type what happened, in English or Hinglish: *"raat 2:20 gate par unknown aadmi khada tha"*. With a Gemini key, vision returns objects, activity and confidence. Without one, an honest parser records only verifiable metadata and holds the frame for review — it never invents a detection.

![Uploaded night-gate image indexed with detected objects and confidence](assets/02-upload-vision.svg)

### 3. Repeat sightings become one alert, not three notifications

The same unknown person seen at 02:20, 02:30 and 02:40 collapses into **one episode** and **one `HIGH` alert**, with the rule, the time window and evidence frames `F-001–F-003` attached.

![One HIGH loitering alert with rule, reason and evidence frames](assets/03-high-alert.svg)

### 4. Ask it what happened — in your own language

*"Gate par raat ko kaun tha?"* Retrieval runs first; the answer is written only from the retrieved frames and cites them. Ask about a helicopter that never appeared and it answers: **"No matching frame — I will not guess."**

![Grounded Hinglish answer citing evidence frames](assets/04-grounded-answer.svg)

### 5. Low confidence goes to a human, not to an alert

A blurry detection at 61% confidence is held in the review queue for approve/reject. It cannot influence alerts until a person decides.

![Human review queue holding a low-confidence detection](assets/05-review-queue.svg)

## Key capabilities

| Capability | Description |
|---|---|
| **Remember** | Every input is indexed by time, zone, object, activity, confidence, source and telemetry, and stays searchable. |
| **Alert with a reason** | Rule, severity, evidence frames, time window, zone, explanation and telemetry — together, every time. |
| **Context across time** | Repeat sightings collapse into one episode: three frames over twenty minutes at night → exactly one `HIGH` alert. |
| **Pattern detection** | The same unknown vehicle entering twice in a day raises a repeat-pattern alert on the second entry. |
| **Honest uncertainty** | Low-confidence detections wait for human judgement; they are never dressed up as facts. |
| **Grounded Q&A** | English and Hinglish questions answered only from the index, with frame citations — or honestly reported as unmatched. |
| **User-defined rules** | Object + zone + time window + minimum count + severity, evaluated live against the user's data. |
| **Any input** | Image, video, text log, CSV, JSON and typed observations enter through one ingestion path. |

### Supported inputs

| Input | Processing |
|---|---|
| **Image** | Thumbnail and metadata indexed. With a Gemini key, vision returns objects, activity, confidence. Without one, size/colour are recorded and the frame is held for review. |
| **Video** | `ffmpeg` extracts up to six frames across the clip; each follows the same perception path as an image. |
| **Text / patrol log** | Each line parsed for time, place, objects, activity, confidence. |
| **CSV / JSON** | Rows and objects indexed as frames. |
| **Typed observation** | *"03:12 at Zorawar Depot, unknown purple tractor entered restricted yard, confidence 91%"* — parsed, indexed, rules re-run instantly. |

## How it works

```text
1. INGEST    The user drops footage or a log, or types what happened.
             The index starts empty; nothing is pre-fed.

2. PERCEIVE  Gemini vision identifies objects, activity and confidence.
             Without a key, an honest parser records what it can and
             routes the rest to human review.

3. JUDGE     The rules engine collapses frames into episodes and raises
             one alert per episode, each with its reason and evidence.

4. ANSWER    Questions retrieve matching frames first; the answer is
             written only from that evidence and cites frame IDs.
```

## Architecture

```mermaid
flowchart LR
    subgraph Inputs["User inputs"]
        A1[Image]
        A2[Video]
        A3[Text log / CSV / JSON]
        A4[Typed observation<br/>English / Hinglish]
    end

    subgraph Server["Application server — Python stdlib HTTP"]
        B[Ingest<br/>timestamp · zone · source]
        C{Perception}
        C1[Gemini vision<br/>objects · activity · confidence]
        C2[Honest generic parser<br/>metadata only, no invention]
        D[(Frame index<br/>in-memory store)]
        E[Rules engine<br/>5 built-in + user rules]
        F[Retrieval<br/>term scoring over frames]
        G[Grounded answer<br/>citation-validated]
    end

    subgraph UI["Operations dashboard"]
        H[Site plan]
        I[Evidence frames]
        J[Alerts with reasons]
        K[Ask what happened]
        L[Human review queue]
    end

    A1 --> B
    A2 -->|ffmpeg frame extraction| B
    A3 --> B
    A4 --> B
    B --> C
    C -->|API key configured| C1
    C -->|no key / vision unavailable| C2
    C1 --> D
    C2 --> D
    D --> E
    D --> F
    F --> G
    E --> J
    E --> L
    D --> H
    D --> I
    G --> K
```

### Answering a question, step by step

```mermaid
sequenceDiagram
    actor User
    participant UI as Dashboard
    participant API as Application server
    participant Index as Frame index
    participant Gemini as Gemini API

    User->>UI: "Gate par raat ko kaun tha?"
    UI->>API: POST /api/ask
    API->>Index: Retrieve matching frames (term scoring)
    alt No matching frame
        API-->>UI: "No matching frame — I will not guess."
    else Matches found
        API->>Gemini: Answer only from these frames, cite frame IDs
        Gemini-->>API: Answer text
        API->>API: Validate that a retrieved frame ID is cited
        alt Citation valid
            API-->>UI: Grounded answer + citations
        else Citation missing or invalid
            API-->>UI: Deterministic index answer + citations
        end
    end
```

### Component responsibilities

| Component | Responsibility |
|---|---|
| **Ingestion** (`ingest_upload`, `ingest_image`, `ingest_video`, `ingest_text`) | Accepts every input type, normalises it into frames with time, zone, source, thumbnail, metadata. |
| **Perception** (`gemini_vision`, `image_fallback`, `parse_text_observation`) | Objects with confidence scores. Vision when a key is configured; otherwise only verifiable metadata. |
| **Frame index** (`Store`) | Frames, user rules, acknowledgements and review decisions for the session. |
| **Rules engine** (`run_rules`) | Built-in + user rules over all frames, episode collapsing, alerts vs review queue. Re-run after every change, so state is always derived from evidence. |
| **Retrieval and answering** (`retrieve`, `grounded_answer`, `gemini_answer`) | Scores frames against the question, answers from the retrieved set only, citation validation, deterministic fallback. |
| **Dashboard** (`index.html`) | Single-page operations console: intake, site plan, evidence, alerts, Q&A, review queue, rule creation. |

## Alert rules engine

| ID | Rule | Condition | Severity |
|---|---|---|---|
| R1 | Night loitering | Person in a zone 00:00–05:00 across frames spanning more than 3 minutes | `HIGH` |
| R2 | Restricted entry | Activity indicates entry into a restricted zone | `MEDIUM` |
| R3 | Repeat unknown vehicle | Same unknown vehicle in 2 or more frames | `MEDIUM` |
| R4 | Dock tamper | Person near the drone dock zone at night (before 06:00) | `HIGH` |
| R5 | Telemetry anomaly | Telemetry anomaly reported, or battery below 20% during patrol | `SAFETY` |
| — | User rule | Object + optional zone + time window + minimum frame count | User-defined |

Rules only consider detections at or above **75% confidence**; anything below goes to the review queue. A known vehicle entering normally in daytime is logged silently and raises nothing.

## Perception and grounded answers

- **Vision:** with `GEMINI_API_KEY` configured, images and extracted video frames go to Gemini with a strict instruction to report only what is visible, returning structured objects, activity and confidence. Transient failures retry up to three times.
- **Fallback:** without a key, images are indexed with thumbnail, dimensions and dominant colour, and held for human review. The system would rather ask than invent.
- **Retrieval before generation:** a question retrieves matching frames first; Gemini answers using only those frames and must cite frame IDs.
- **Citation validation:** an answer that cites no retrieved frame is discarded and replaced with a deterministic answer assembled from the index.
- **Refusal to guess:** an empty index or an unmatched question returns an explicit no-match response.

## Data model and database design

### Prototype store

The prototype keeps its index in memory (`Store` in `app.py`) — deliberate for a self-contained demo: nothing to provision, and **Clear everything** returns the system to a provably empty state. The trade-off is stated in [Limitations](#limitations-and-roadmap): data does not survive a restart.

| Entity | Fields |
|---|---|
| **Frame** | `id` (`F-001`), `time`, `zone`, `objects[]`, `activity`, `source`, `telemetry {alt, battery}`, `thumb`, `meta`, `search_text` |
| **Detected object** | `label`, `detail`, `confidence` (0–1, clamped) |
| **Alert** (derived) | `id` (`A-1`), `severity`, `rule`, `title`, `frames[]`, `time` window, `zone`, `why`, `telemetry`, `status` |
| **Review item** (derived) | `frame`, `time`, `zone`, `detail`, `confidence`, `why` |
| **User rule** | `name`, `object`, `zone`, `from`, `to`, `min_count`, `severity` |
| **Acknowledgement / review decision** | alert IDs acknowledged; frame IDs approved or rejected |

Alerts and review items are **derived, not stored** — recomputed from frames on every state read, so an alert can never disagree with the evidence behind it.

### Production database design

The same model maps directly onto PostgreSQL, with frame images in object storage and only metadata in the database:

```mermaid
erDiagram
    SITES ||--o{ ZONES : contains
    SITES ||--o{ DOCKS : hosts
    DOCKS ||--o{ PATROLS : flies
    PATROLS ||--o{ FRAMES : captures
    ZONES ||--o{ FRAMES : located_in
    FRAMES ||--o{ DETECTIONS : contains
    FRAMES ||--o{ ALERT_FRAMES : evidence_for
    ALERTS ||--o{ ALERT_FRAMES : cites
    RULES ||--o{ ALERTS : raises
    DETECTIONS ||--o| REVIEW_ITEMS : held_for
    USERS ||--o{ REVIEW_ITEMS : decides
    USERS ||--o{ ALERTS : acknowledges

    SITES { uuid id PK
        text name
        timestamptz created_at }
    ZONES { uuid id PK
        uuid site_id FK
        text name
        boolean restricted
        geometry boundary }
    DOCKS { uuid id PK
        uuid site_id FK
        text name
        text status }
    PATROLS { uuid id PK
        uuid dock_id FK
        timestamptz started_at
        timestamptz ended_at }
    FRAMES { uuid id PK
        uuid patrol_id FK
        uuid zone_id FK
        timestamptz captured_at
        text activity
        text source
        text storage_key
        numeric altitude_m
        int battery_pct
        double_precision gps_lat
        double_precision gps_lng
        vector embedding }
    DETECTIONS { uuid id PK
        uuid frame_id FK
        text label
        text detail
        numeric confidence }
    RULES { uuid id PK
        uuid site_id FK
        text name
        text object_match
        uuid zone_id FK
        time window_from
        time window_to
        int min_count
        text severity
        boolean enabled }
    ALERTS { uuid id PK
        uuid rule_id FK
        text severity
        text title
        text why
        timestamptz window_start
        timestamptz window_end
        text status
        uuid acknowledged_by FK }
    ALERT_FRAMES { uuid alert_id FK
        uuid frame_id FK }
    REVIEW_ITEMS { uuid id PK
        uuid detection_id FK
        text status
        uuid decided_by FK
        timestamptz decided_at }
    USERS { uuid id PK
        text name
        text email
        text role }
```

- **Frames are the source of truth.** Detections, alerts and answers trace back to frame rows; `alert_frames` makes every alert's evidence explicit and auditable.
- **Object storage for pixels, database for metadata.** `frames.storage_key` points at S3-compatible storage; thumbnails generated on ingest.
- **Semantic search** via a `pgvector` embedding on `frames`, complementing exact filters on zone, time and label.
- **Indexes** on `(zone_id, captured_at)`, `(patrol_id, captured_at)`, detection `label`, and a GIN index over activity/detail text.
- **Episode collapsing** stays in the rules layer, so alert history remains explainable.

## API reference

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/` | Operations dashboard |
| `GET` | `/api/health` | `{ ok, frames, mode, gemini_configured }` |
| `GET` | `/api/state` | Frames, alerts, review queue, user rules, statistics |
| `POST` | `/api/upload` | Upload image, video, text, CSV or JSON for indexing |
| `POST` | `/api/observe` | Typed observation in English or Hinglish |
| `POST` | `/api/frame` | Add a structured frame directly |
| `POST` | `/api/rule` | Create a user-defined alert rule |
| `POST` | `/api/ask` | Ask a question; cited, grounded answer |
| `POST` | `/api/sample` | Load the optional sample patrol (explicit opt-in only) |
| `POST` | `/api/clear` | Clear everything back to the empty state |
| `POST` | `/api/ack` | Acknowledge an alert |
| `POST` | `/api/review` | Approve or reject a held low-confidence detection |

```bash
# Ask the patrol what happened
curl -X POST https://flytbase-agent.onrender.com/api/ask \
  -H 'Content-Type: application/json' \
  -d '{"question": "Gate par raat ko kaun tha?"}'
```

## Technology stack

| Layer | Technology |
|---|---|
| Backend | Python 3.12, standard-library HTTP server — no web framework |
| Frontend | Single-page HTML/CSS/JavaScript dashboard, no build step |
| AI perception | Google Gemini vision (optional, key-gated) |
| AI answering | Gemini over retrieved frames, citation-validated, deterministic fallback |
| Video | `ffmpeg` frame extraction |
| Images | Pillow (thumbnails, metadata) |
| Deployment | Render blueprint (`render.yaml`); `Dockerfile` and `Procfile` also provided |
| Storage (prototype) | In-memory frame index |
| Storage (production design) | PostgreSQL + pgvector, S3-compatible object storage |

## Getting started

**Prerequisites:** Python 3.12+ · `ffmpeg` on PATH for video uploads (optional) · a Gemini API key (optional, recommended for vision)

```bash
git clone https://github.com/yash2595/flytbase-agent.git
cd flytbase-agent
pip install -r requirements.txt
python3 app.py
```

Open http://localhost:8010 — the dashboard starts empty. Drop in an image, a log, or type an observation and watch it respond.

### Enable Gemini perception

```bash
cp .env.example .env
# Edit .env and set GEMINI_API_KEY to your key.
```

`.env` is git-ignored and must never be committed. Without a key the app stays fully functional: honest-parser perception, review queue, deterministic grounded Q&A.

| Variable | Purpose |
|---|---|
| `GEMINI_API_KEY` | Enables Gemini vision and grounded generated answers |
| `GEMINI_MODEL` | Model name; defaults to `gemini-3.5-flash-lite` |
| `PORT` | Port to bind; defaults to `8010` locally, set by the host in production |

## Deployment

| Path | File | Notes |
|---|---|---|
| Render blueprint | `render.yaml` | Free web service, health check `/api/health`, `GEMINI_API_KEY` prompted as a secret at deploy (`sync: false`) — never stored in the repo |
| Docker | `Dockerfile` | `python:3.12-slim` + `ffmpeg`; Hugging Face Spaces or any container host |
| Procfile | `Procfile` | Procfile-based platforms |

Live instance: **https://flytbase-agent.onrender.com/**

## Testing

```bash
python3 tests.py
```

**12/12 tests pass**, every case on random, unseen inputs — never the sample data:

| # | Test | What it proves |
|---|---|---|
| 1 | Starts empty | No seeded or pre-fed data |
| 2 | Empty Q&A honest | Questions on an empty index are refused, not guessed |
| 3 | Unseen text parsed | A novel typed observation is understood |
| 4 | Restricted rule on user data | Rules fire on user input, not fixtures |
| 5 | Image indexed with thumbnail | Uploads become searchable frames |
| 6 | No invented objects without vision | The fallback never fabricates detections |
| 7 | Loitering from user CSV | Episode collapsing works on imported data |
| 8 | Q&A cites user frame | Answers reference real evidence |
| 9 | Unknown query refuses | No match means no answer |
| 10 | Custom rule fires | User-defined rules evaluate live |
| 11 | Sample opt-in adds | Sample data loads only on explicit request |
| 12 | Clear back to empty | State resets completely |

The video path was verified separately (unseen clip → six extracted frames with thumbnails), and live Gemini vision was verified on a random scene — house, red car and person identified with confidence scores, followed by a grounded Hinglish answer citing the relevant frames.

## Security and privacy

- The Gemini key lives only in a local `.env` or the host's secret store — git-ignored, never committed, never logged. `/api/health` reports only whether a key is configured, never its value.
- Uploaded footage is processed for indexing and shared with no third party other than the configured Gemini API for perception.
- Answers are constrained to the user's own index; the model sees only the retrieved frames for a question.
- Low-confidence detections need a human decision before they can influence alerts.

## Scalability

1. **Frame sampling and change detection first** — vision only on frames that changed.
2. **Queue workers per dock** — ingestion/perception as async jobs; a busy dock never blocks the dashboard.
3. **PostgreSQL + pgvector** — metadata, rules, alerts and semantic retrieval in one store.
4. **Object storage** — originals and thumbnails outside the database, signed URLs.
5. **Live ingestion** — RTSP from docks and MAVLink telemetry replacing file uploads, feeding the same frame index.

## Limitations and roadmap

Stated plainly, so the demo is never mistaken for more than it is:

- **In-memory store** — data does not survive a restart; the production schema above is designed, not yet implemented.
- **No authentication** — single-operator demo; production needs accounts, roles, per-site access control.
- **Simulated telemetry** — altitude/battery accompany frames; no live drone or dock connection yet.
- **Schematic site plan** — zones laid out from the data for orientation, not a surveyed map.
- **Free-tier hosting** — the live instance sleeps when idle; first request may take up to a minute.

**Roadmap, in order:** persistent PostgreSQL store → authentication and multi-site support → RTSP/MAVLink live ingestion → pgvector semantic search → notification channels for `HIGH` alerts.

## Project structure

```text
flytbase-agent/
├── app.py                  # Server, ingestion, perception, rules engine, Q&A
├── index.html              # Operations dashboard (single page, no build step)
├── tests.py                # 12 unseen-input tests
├── assets/                 # Real session screenshots used in this README
│   ├── 01-empty-dashboard.svg
│   ├── 02-upload-vision.svg
│   ├── 03-high-alert.svg
│   ├── 04-grounded-answer.svg
│   ├── 05-review-queue.svg
│   └── 06-final-dashboard.svg
├── render.yaml             # Render blueprint (secret prompted at deploy)
├── Dockerfile              # Container image with ffmpeg
├── Procfile                # Procfile-based hosting
├── requirements.txt        # Pillow
├── .env.example            # Copy to .env and add your Gemini key
├── REPORT-DRAFT.md         # Assignment report: approach, testing, AI usage, limits
└── REQUIREMENTS-AUDIT.md   # Requirement-by-requirement checklist
```

---

<div align="center">

**Built by [Yash Mishra](https://github.com/yash2595)** — AI + Full-Stack Developer

[Live demo](https://flytbase-agent.onrender.com/) · [Portfolio](https://yash2595.github.io/Portfolio/) · [GitHub](https://github.com/yash2595)

<sub>Starts empty. Remembers everything you show it. Alerts only when it matters. Shows its evidence.</sub>

</div>
