# FlytBase Patrol Intelligence

**A drone patrol agent that remembers what it saw, alerts only when it matters, and shows its evidence.**

[![Live Demo](https://img.shields.io/badge/Live_Demo-flytbase--agent.onrender.com-2ea44f?style=for-the-badge)](https://flytbase-agent.onrender.com/)
[![Tests](https://img.shields.io/badge/Tests-12%2F12_passing-2ea44f?style=for-the-badge)](#testing)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](#technology-stack)
[![Gemini](https://img.shields.io/badge/Gemini-Vision_%2B_Grounded_Q%26A-4285F4?style=for-the-badge&logo=google&logoColor=white)](#perception-and-grounded-answers)

| | |
|---|---|
| **Live application** | https://flytbase-agent.onrender.com/ |
| **Health check** | https://flytbase-agent.onrender.com/api/health |
| **Repository** | https://github.com/yash2595/flytbase-agent |
| **Author** | [Yash Mishra](https://github.com/yash2595) — AI + Full-Stack Developer |
| **Portfolio** | https://yash2595.github.io/Portfolio/ |

> **Note on the live link:** the demo runs on Render's free tier. After a period of inactivity the instance sleeps, so the first request may take up to a minute to wake. Every request after that is fast.

---

## Table of Contents

- [Overview](#overview)
- [Screenshots](#screenshots)
- [Key Capabilities](#key-capabilities)
- [How It Works](#how-it-works)
- [Architecture](#architecture)
- [Data Model and Database Design](#data-model-and-database-design)
- [Alert Rules Engine](#alert-rules-engine)
- [Perception and Grounded Answers](#perception-and-grounded-answers)
- [API Reference](#api-reference)
- [Technology Stack](#technology-stack)
- [Getting Started](#getting-started)
- [Deployment](#deployment)
- [Testing](#testing)
- [Security and Privacy](#security-and-privacy)
- [Scalability](#scalability)
- [Limitations and Roadmap](#limitations-and-roadmap)
- [Project Structure](#project-structure)

---

## Overview

Property owners do not want to watch hours of drone patrol video. They want to be interrupted only when something matters — and they want proof when it does.

FlytBase Patrol Intelligence is an agentic layer over patrol footage. It indexes every frame by time, zone, object, activity and confidence; groups repeat sightings of the same person or vehicle into a single episode; applies alert rules; and answers questions strictly from the evidence it holds, citing the exact frames behind every answer.

Three design commitments run through the whole system:

1. **Dynamic, not pre-fed.** The index starts empty. Whatever the user provides — an image, a video, a patrol log, CSV/JSON, or a typed observation in English or Hinglish — becomes the data. Rules and questions run only on that data. An optional sample patrol exists behind a clearly labelled button and is never loaded by default.
2. **No black box.** Every alert carries the rule that fired, the evidence frames, the time window, the zone and the drone telemetry. Every answer cites frame IDs such as `F-001`.
3. **Honest uncertainty.** Detections below 75% confidence never raise an alert. They wait in a human review queue for approval or rejection. If a question matches nothing in the index, the agent says so instead of guessing.

## Screenshots

### Operations dashboard — site plan, evidence and alerts with reasons

![FlytBase Patrol Intelligence dashboard: site plan built from user zones, evidence frames, and alerts with reasons](assets/dashboard.svg)

*The headline states how many moments need attention. The site plan is built from the zones in the user's own data, with red pins where attention is required. Alerts on the right show severity, the reason, and the evidence frames behind each one.*

### Grounded Q&A — answers cite the frames they came from

![Asking "Gate par raat ko kaun tha?" and receiving a grounded, cited answer](assets/ask-evidence.svg)

*Questions can be asked in English or Hinglish. The answer is generated only from retrieved frames, includes the time and zone, and cites `F-001, F-002, F-003`. A question with no matching evidence receives an honest "no matching frame" response.*

## Key Capabilities

| Capability | Description |
|---|---|
| **Remember** | Every input is indexed by time, zone, object, activity, confidence, source and telemetry, and is searchable afterwards. |
| **Alert with a reason** | Each alert shows the rule, severity, evidence frames, time window, zone, explanation and telemetry together. |
| **Context across time** | Repeat sightings collapse into one episode. A person seen in three frames over four minutes at night produces exactly one `HIGH` alert, not three notifications. |
| **Pattern detection** | The same unknown vehicle entering twice in a day raises a repeat-pattern alert on the second entry. |
| **Honest uncertainty** | Low-confidence detections are held for human judgement in a review queue; they are never dressed up as facts. |
| **Grounded Q&A** | English and Hinglish questions are answered only from the index, with frame citations, or honestly reported as unmatched. |
| **User-defined rules** | Object + zone + time window + minimum count + severity, evaluated live against the user's data. |
| **Any input** | Image, video, text log, CSV, JSON and typed observations all enter through one ingestion path. |

### Supported inputs

| Input | Processing |
|---|---|
| **Image** | Thumbnail and metadata are indexed. With a Gemini key, vision returns objects, activity and confidence. Without one, a generic parser records size and colour and holds the frame for review — it never invents a detection. |
| **Video** | `ffmpeg` extracts up to six frames across the clip; each frame follows the same perception path as an image. |
| **Text / patrol log** | Each line is parsed for time, place, objects, activity and confidence. |
| **CSV / JSON** | Rows and objects are indexed as frames. |
| **Typed observation** | Natural language such as *"03:12 at Zorawar Depot, unknown purple tractor entered restricted yard, confidence 91%"* is parsed, indexed, and rules re-run instantly. |

## How It Works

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

### Request flow — answering a question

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
| **Ingestion** (`ingest_upload`, `ingest_image`, `ingest_video`, `ingest_text`) | Accepts every input type, normalises it into frames with time, zone, source, thumbnail and metadata. |
| **Perception** (`gemini_vision`, `image_fallback`, `parse_text_observation`) | Produces objects with confidence scores. Vision is used when a key is configured; otherwise the parser records only verifiable metadata. |
| **Frame index** (`Store`) | Holds frames, user rules, acknowledgements and review decisions for the session. |
| **Rules engine** (`run_rules`) | Evaluates built-in and user rules over all frames, collapses episodes, and separates alerts from the review queue. It is re-run after every change, so state is always derived from evidence. |
| **Retrieval and answering** (`retrieve`, `grounded_answer`, `gemini_answer`) | Scores frames against the question, then answers from the retrieved set only, with citation validation and a deterministic fallback. |
| **Dashboard** (`index.html`) | Single-page operations console: intake, site plan, evidence, alerts, Q&A, review queue and rule creation. |

## Data Model and Database Design

### Current prototype store

The prototype keeps its index in memory (`Store` in `app.py`). This is deliberate for a self-contained demo: there is no database to provision, and **Clear everything** returns the system to a provably empty state. The trade-off is stated plainly in [Limitations](#limitations-and-roadmap): data does not survive a restart.

The in-memory model is already relational in shape:

| Entity | Fields |
|---|---|
| **Frame** | `id` (`F-001`), `time`, `zone`, `objects[]`, `activity`, `source`, `telemetry {alt, battery}`, `thumb`, `meta`, `search_text` |
| **Detected object** | `label`, `detail`, `confidence` (0–1, clamped) |
| **Alert** (derived) | `id` (`A-1`), `severity`, `rule`, `title`, `frames[]`, `time` window, `zone`, `why`, `telemetry`, `status` |
| **Review item** (derived) | `frame`, `time`, `zone`, `detail`, `confidence`, `why` |
| **User rule** | `name`, `object`, `zone`, `from`, `to`, `min_count`, `severity` |
| **Acknowledgement / review decision** | alert IDs acknowledged; frame IDs approved or rejected |

Alerts and review items are **derived, not stored**: they are recomputed from frames on every state read. That guarantees an alert can never disagree with the evidence behind it.

### Production database design

For a multi-dock deployment the same model maps directly onto PostgreSQL, with frame images in object storage and only metadata in the database:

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

    SITES {
        uuid id PK
        text name
        timestamptz created_at
    }
    ZONES {
        uuid id PK
        uuid site_id FK
        text name
        boolean restricted
        geometry boundary
    }
    DOCKS {
        uuid id PK
        uuid site_id FK
        text name
        text status
    }
    PATROLS {
        uuid id PK
        uuid dock_id FK
        timestamptz started_at
        timestamptz ended_at
    }
    FRAMES {
        uuid id PK
        uuid patrol_id FK
        uuid zone_id FK
        timestamptz captured_at
        text activity
        text source
        text storage_key
        numeric altitude_m
        int battery_pct
        double precision gps_lat
        double precision gps_lng
        vector embedding
    }
    DETECTIONS {
        uuid id PK
        uuid frame_id FK
        text label
        text detail
        numeric confidence
    }
    RULES {
        uuid id PK
        uuid site_id FK
        text name
        text object_match
        uuid zone_id FK
        time window_from
        time window_to
        int min_count
        text severity
        boolean enabled
    }
    ALERTS {
        uuid id PK
        uuid rule_id FK
        text severity
        text title
        text why
        timestamptz window_start
        timestamptz window_end
        text status
        uuid acknowledged_by FK
    }
    ALERT_FRAMES {
        uuid alert_id FK
        uuid frame_id FK
    }
    REVIEW_ITEMS {
        uuid id PK
        uuid detection_id FK
        text status
        uuid decided_by FK
        timestamptz decided_at
    }
    USERS {
        uuid id PK
        text name
        text email
        text role
    }
```

Design notes:

- **Frames are the source of truth.** Detections, alerts and answers all trace back to frame rows; `alert_frames` makes every alert's evidence explicit and auditable.
- **Object storage for pixels, database for metadata.** `frames.storage_key` points at the image in S3-compatible storage; thumbnails are generated on ingest.
- **Semantic search** via a `pgvector` embedding column on `frames`, complementing exact filters on zone, time and object label.
- **Indexes** on `(zone_id, captured_at)`, `(patrol_id, captured_at)`, detection `label`, and a GIN index over activity/detail text for retrieval.
- **Episode collapsing** stays in the rules layer, so alert history remains explainable rather than being baked into ingestion.

## Alert Rules Engine

| ID | Rule | Condition | Severity |
|---|---|---|---|
| R1 | Night loitering | Person in a zone between 00:00–05:00 across frames spanning more than 3 minutes | `HIGH` |
| R2 | Restricted entry | Activity indicates entry into a restricted zone | `MEDIUM` |
| R3 | Repeat unknown vehicle | Same unknown vehicle detected in 2 or more frames | `MEDIUM` |
| R4 | Dock tamper | Person near the drone dock zone at night (before 06:00) | `HIGH` |
| R5 | Telemetry anomaly | Telemetry anomaly reported, or battery below 20% during patrol | `SAFETY` |
| — | User rule | Object + optional zone + time window + minimum frame count, chosen severity | User-defined |

Rules only consider detections at or above 75% confidence. Anything below that threshold is routed to the review queue instead. A known vehicle entering normally in daytime is logged silently and raises nothing.

## Perception and Grounded Answers

- **Vision:** when `GEMINI_API_KEY` is configured, uploaded images and extracted video frames are sent to Gemini with a strict instruction to report only what is visible, returning structured objects, activity and confidence. Transient API failures are retried up to three times.
- **Fallback:** without a key, images are indexed with thumbnail, dimensions and dominant colour, and held for human review. The system would rather ask than invent.
- **Retrieval before generation:** a question first retrieves matching frames from the index. Gemini is then asked to answer using only those frames and to cite frame IDs.
- **Citation validation:** if the generated answer does not cite a retrieved frame, it is discarded and replaced with a deterministic answer assembled directly from the index.
- **Refusal to guess:** an empty index or a question with no matching frame returns an explicit no-match response.

## API Reference

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/` | Operations dashboard |
| `GET` | `/api/health` | Service health: `{ ok, frames, mode, gemini_configured }` |
| `GET` | `/api/state` | Full state: frames, alerts, review queue, user rules, statistics |
| `POST` | `/api/upload` | Upload an image, video, text, CSV or JSON file for indexing |
| `POST` | `/api/observe` | Add a typed observation in English or Hinglish |
| `POST` | `/api/frame` | Add a structured frame directly |
| `POST` | `/api/rule` | Create a user-defined alert rule |
| `POST` | `/api/ask` | Ask a question; returns a cited, grounded answer |
| `POST` | `/api/sample` | Load the optional sample patrol (explicit opt-in only) |
| `POST` | `/api/clear` | Clear everything back to the empty state |
| `POST` | `/api/ack` | Acknowledge an alert |
| `POST` | `/api/review` | Approve or reject a held low-confidence detection |

## Technology Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.12, standard-library HTTP server — no web framework |
| Frontend | Single-page HTML/CSS/JavaScript dashboard, no build step |
| AI perception | Google Gemini vision (optional, key-gated) |
| AI answering | Google Gemini over retrieved frames, citation-validated, deterministic fallback |
| Video processing | `ffmpeg` frame extraction |
| Image handling | Pillow (thumbnails and metadata) |
| Deployment | Render (blueprint in `render.yaml`); `Dockerfile` and `Procfile` also provided |
| Storage (prototype) | In-memory frame index |
| Storage (production design) | PostgreSQL + pgvector, S3-compatible object storage |

## Getting Started

### Prerequisites

- Python 3.12 or later
- `ffmpeg` on the PATH for video uploads (optional)
- A Gemini API key (optional, recommended for vision perception)

### Run locally

```bash
git clone https://github.com/yash2595/flytbase-agent.git
cd flytbase-agent
pip install -r requirements.txt
python3 app.py
```

Open http://localhost:8010. The dashboard starts empty — drop in an image, a log, or type an observation to see it respond.

### Enable Gemini perception

```bash
cp .env.example .env
# Edit .env and set GEMINI_API_KEY to your key.
```

`.env` is git-ignored and must never be committed. Without a key the application remains fully functional: perception falls back to the honest parser and the review queue, and Q&A uses the deterministic grounded answer.

| Environment variable | Purpose |
|---|---|
| `GEMINI_API_KEY` | Enables Gemini vision and grounded generated answers |
| `GEMINI_MODEL` | Model name; defaults to `gemini-3.5-flash-lite` |
| `PORT` | Port to bind; defaults to `8010` locally, set by the host in production |

## Deployment

The repository ships three deployment paths:

| Path | File | Notes |
|---|---|---|
| Render blueprint | `render.yaml` | Free web service, health check on `/api/health`, `GEMINI_API_KEY` prompted as a secret at deploy time (`sync: false`) — the key value is never stored in the repository |
| Docker | `Dockerfile` | `python:3.12-slim` with `ffmpeg`, suitable for Hugging Face Spaces or any container host |
| Procfile | `Procfile` | For Procfile-based platforms |

The live instance runs on Render: **https://flytbase-agent.onrender.com/**

## Testing

```bash
python3 tests.py
```

**12/12 tests pass**, and every case runs on random, unseen inputs rather than the sample data:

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
| 12 | Clear back to empty | State can be reset completely |

The video path was verified separately: an unseen clip produced six extracted frames with thumbnails. Live Gemini vision was verified on a random scene, correctly identifying a house, a red car and a person with confidence scores, and a Hinglish question received a grounded answer citing the relevant frames.

## Security and Privacy

- The Gemini API key lives only in a local `.env` file or the host's secret store. It is git-ignored, never committed, and never printed in logs or responses. The health endpoint reports only whether a key is configured, never its value.
- Uploaded footage is processed for indexing and is not shared with any third party other than the configured Gemini API for perception.
- Answers are constrained to the user's own index; the model is never given data beyond the retrieved frames for a question.
- Low-confidence detections require a human decision before they can influence alerts.

## Scalability

The prototype is intentionally small, but the path to production scale is direct:

1. **Frame sampling and change detection first** — run the vision model only on frames that changed, not on every frame of video.
2. **Queue workers per dock** — ingestion and perception become asynchronous jobs, so a busy dock never blocks the dashboard.
3. **PostgreSQL + pgvector** — metadata, rules, alerts and semantic retrieval in one store, as designed above.
4. **Object storage** — original frames and thumbnails outside the database, served via signed URLs.
5. **Live ingestion** — RTSP streams from docks and MAVLink telemetry replacing file uploads, feeding the same frame index.

## Limitations and Roadmap

Stated plainly, so the demo is never mistaken for more than it is:

- **In-memory store.** Data does not survive a restart. The production schema above is designed but not yet implemented.
- **No authentication.** The prototype is a single-operator demo; production needs user accounts, roles and per-site access control.
- **Simulated telemetry.** Altitude and battery accompany frames, but there is no live drone or dock connection yet.
- **Site plan is schematic.** Zones are laid out from the data for orientation; it is not a surveyed map.
- **Free-tier hosting.** The live instance sleeps when idle and may take up to a minute to wake.

Roadmap, in order: persistent PostgreSQL store, authentication and multi-site support, RTSP/MAVLink live ingestion, pgvector semantic search, and notification channels for `HIGH` alerts.

## Project Structure

```text
flytbase-agent/
├── app.py                  # Server, ingestion, perception, rules engine, Q&A
├── index.html              # Operations dashboard (single page, no build step)
├── tests.py                # 12 unseen-input tests
├── assets/
│   ├── dashboard.svg       # Dashboard screenshot
│   └── ask-evidence.svg    # Grounded Qask-evidence.png    # Grounded Q&A screenshotA screenshot
├── render.yaml             # Render blueprint (secret prompted at deploy)
├── Dockerfile              # Container image with ffmpeg
├── Procfile                # Procfile-based hosting
├── requirements.txt        # Pillow
├── .env.example            # Copy to .env and add your Gemini key
├── REPORT-DRAFT.md         # Assignment report: approach, testing, AI usage, limits
└── REQUIREMENTS-AUDIT.md   # Requirement-by-requirement checklist
```

---

Built by [Yash Mishra](https://github.com/yash2595) — AI + Full-Stack developer.
Live demo: https://flytbase-agent.onrender.com/ · Portfolio: https://yash2595.github.io/Portfolio/
