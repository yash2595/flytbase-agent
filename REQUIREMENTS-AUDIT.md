# FlytBase Requirements Audit — 29 Dec 2026

Source: assignment pack (email hello@flytbase.com, deadline 31 Dec 2026 4:59 PM IST).
Rule applied: requirement se kam nahi, zyada chalega.

## Feature checklist
| # | Requirement (pack) | Status | Proof |
|---|---|---|---|
| 1 | Remember: frames indexed by time/zone/object/event, queryable | ✅ Exceeds | 18 seed frames + user frames; search `/`, zone chips, site plan filter; "blue truck" → F-002 cited (test) |
| 2 | Alert with reason: rule + frame + telemetry, severity | ✅ | 5 alerts, each Why + evidence frame IDs + altitude/battery/GPS |
| 3 | Context across time: same vehicle/person tracked, daily summary | ✅ Exceeds | Repeat SUV pattern alert; loitering episode across 4 frames; Daily summary chip/API |
| 4 | R1 loitering gate night >3 min → HIGH, one episode | ✅ | F-012–F-015 → exactly 1 HIGH (test) |
| 5 | R2 restricted zone entry → MEDIUM | ✅ | Motorcycle garage 19:10 MEDIUM |
| 6 | R3 repeat unknown vehicle 2+ → MEDIUM on 2nd | ✅ | Silver SUV 11:05 + 17:30 |
| 7 | R4 dock tamper zone → HIGH | ✅ | Person at dock 02:20 HIGH |
| 8 | R5 telemetry anomaly → SAFETY | ✅ | Altitude drop/GPS jump/16% battery SAFETY |
| 9 | Known vehicle daytime → log only, no alert | ✅ | White hatchback 06:00/05:30 indexed, no alert |
| 10 | Low confidence → review queue, no HIGH | ✅ Exceeds | Bag 61% in review; Approve/Reject actions work |
| 11 | Q&A only from index, cites frame IDs, refuses guess | ✅ Exceeds | English + Hinglish; "purple elephant" → no citations, refusal (test) |
| 12 | Dashboard: live feed, timeline, alerts-why, search, summary | ✅ Exceeds | Site plan, patrol timeline, frame cards, replay patrol animation, evidence drawer |
| 13 | Architecture + scale story in report | ✅ Draft | REPORT-DRAFT.md (sampling/change-detection, queue per dock, object storage) |
| 14 | Testing table with results | ✅ | REPORT-DRAFT.md + tests.py 13/13 pass |
| 15 | AI tool usage specifics | ✅ Draft | REPORT-DRAFT.md |
| 16 | Assumptions, limits, next steps | ✅ Draft | REPORT-DRAFT.md |

## Beyond requirements (extra)
- User adds ANY free-text observation → parsed, indexed, rules re-run instantly (verified F-019)
- User-defined rules (object/zone/window/severity) evaluated on past + future frames (verified alerts 5→6)
- Scenario generator for any site/seed/intensity; bulk JSON/CSV import; structured frame form
- Optional Gemini backend via private .env, citation-validated, grounded fallback (key blank, never hardcoded)
- Acknowledge alerts, review approve/reject, zone filter, keyboard `/` search, toasts, replay with drone moving on site plan
- Premium UI: dark sidebar, Linear/Stripe-style cards, frame scene thumbnails by time-of-day, evidence drawer

## Submission checklist (3 links required)
| Item | Status |
|---|---|
| Deployed prototype link | ⏳ NOT DONE — local only (localhost:8010). Needs GitHub Pages static or Render deploy |
| Report PDF/Doc | ⏳ Draft ready (REPORT-DRAFT.md), PDF not generated |
| 5–8 min video, own voice (no voice = rejected) | ⏳ NOT DONE — Yash personally; script in pack |
| Deadline | 31 Dec 2026, 4:59 PM IST — submit by 2 PM buffer |

## Verification run (29 Dec)
- tests.py: 13/13 PASS
- /api/health ok, 18 frames; /api/ask Hinglish cited F-012…; custom rule alerts 5→6; scenario +5 frames; reset back to 18/5/2/1
- Screenshot visually verified: stats 18/5/2/1/5, site plan, timeline, alerts, frame cards render
