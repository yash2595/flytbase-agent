# Patrol Intelligence — FlytBase Agentic AI Assignment

**Yash Mishra**

## The idea in one line

A drone dock generates hours of patrol video nobody watches. The agent's job is memory plus judgement: remember everything, interrupt rarely, and always show proof.

## What I built

A working prototype that ingests patrol frames (structured the way a vision model's output would be: objects, activity, confidence, telemetry) and turns them into three things a property owner actually wants:

1. **A short list of moments that matter** — episodes, not frame spam. A person loitering at the gate across four frames produces exactly one high-severity alert.
2. **The reason behind every alert** — the rule that fired, the evidence frames, and the drone's altitude, battery and GPS at that moment. No black box.
3. **Answers you can check** — ask *"Gate par raat ko kaun tha?"* or *"Blue truck kitni baar aaya?"* and the reply cites frame IDs. Ask about something that never happened and it refuses to guess.

Uncertain detections (below 75% confidence) never become alarms on their own; they wait in a human review queue. Normal, known activity is indexed and searchable but stays silent.

## Design choices I can defend

- **Episodes, not frames.** Alert spam is how security tools get muted. The same object across frames is merged before any rule fires.
- **A confidence gate.** A blurry unattended bag at 61% should not wake an owner at 2 AM — but it should not be forgotten either. Hence the review queue.
- **White-box by default.** This comes from my Vaani AI work: an agent that narrates what it understood, what it is doing and what it verified earns trust that a fluent black box cannot.
- **Retrieval-only answers.** Fluency is cheap; citations are what make an answer trustworthy. Gemini is optional and, when enabled, may only write from retrieved frames with validated citations.

## It is not a fixed demo

The evaluator can push it: type a free-text observation and watch it get parsed, indexed and judged; write a custom rule and see it evaluate against every frame; import bulk frames or generate a patrol for a different site; acknowledge alerts and approve or reject review items. The system responds to input it has never seen.

## Testing — 13/13 passing

| Case | Expected | Result |
|---|---|---|
| Blue truck at garage, query "truck" | frame returned with citation | Pass |
| Person at gate 00:01–00:07, four frames | exactly one HIGH episode | Pass |
| Known vehicle, daytime | logged silently, no alert | Pass |
| Unknown SUV enters twice | pattern alert on second entry | Pass |
| Person near dock at 02:20 | HIGH alert | Pass |
| Altitude drop, GPS jump, 16% battery | SAFETY alert | Pass |
| Unattended bag, 61% confidence | review queue, no alert | Pass |
| "Gate par raat ko kaun tha?" | cited answer | Pass |
| "Purple elephant spaceship" | refuses to guess | Pass |
| Free-text observation, custom rule, scenario, summary | all respond correctly | Pass |

## How I used AI tools

I used an AI coding assistant to scaffold, then overruled it where it mattered: per-frame alerts became per-episode after the first version spammed four alerts for one loiterer; the confidence gate was added after a low-confidence detection raised a HIGH; free-text Q&A was replaced with cited retrieval. Tests were written against these failure modes, not the happy path.

## Limits and next steps

Simulated frames, one property, one day. With more time: a real vision model over RTSP with change-detection sampling, re-identification across days ("same SUV as Tuesday?"), a multi-dock fleet timeline, clip-attached push alerts, and a feedback loop where owner dismissals tune rule thresholds.
