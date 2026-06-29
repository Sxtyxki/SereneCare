# SereneCare Dashboard Design Spec
**Date:** 2026-06-29

## Overview
Add a Flask + SocketIO web app that wires all existing SereneCare modules into a hybrid-deployed system with two UIs: a caregiver dashboard and an elder-facing interactive screen.

## Architecture
Single Flask app (`app.py`) serving two routes. A background thread runs the monitoring loop every 2 seconds. ngrok exposes the caregiver dashboard remotely.

**New files:** `app.py`, `sensor.py`, `templates/elder.html`, `templates/caregiver.html`, `static/elder.js`, `static/caregiver.js`

## Sensor Layer (`sensor.py`)
Wraps simulation or mmWave radar behind a single `Sensor.read() → dict` interface. Default is simulation mode — elder UI buttons set internal state that produces realistic feature dicts. Switch to real LD2410B radar via `SENSOR_MODE = "radar"` config flag.

## Elder UI (`/elder`)
Large-screen, high-contrast layout for a touchscreen. Three zones: top status bar (clock + green/yellow/red status dot), center action buttons (SOS, I Fell, I Need Water, Medicine, I'm Fine), bottom voice bar (tap or speak). Buttons POST to `/api/trigger`. Voice pipeline calls `/api/voice` using existing `voice_ai.py`. Status dot updates in real time via SocketIO.

## Caregiver Dashboard (`/caregiver`)
Four-panel layout: live status (risk class, last motion, simulated HR, inactivity flag), recent alerts list with Ack buttons, 24h analytics (alert count, activity bar). Live status updates every 2s via SocketIO `status` event. New alerts pushed via `alert` event. Ack calls `/api/ack/<id>`, logs to SQLite, pushes `ack` event back to elder page.

## Data Flow
```
sensor.read() → MotionFeatureExtractor → HealthRiskPredictor
→ InactivityMonitor → db.insert_alert() + notifier.send_alert()
→ socketio.emit('alert') + socketio.emit('status')
```

## API Endpoints
- `GET /elder` — elder UI page
- `GET /caregiver` — caregiver dashboard
- `POST /api/trigger` — elder button press, body: `{event: "sos"|"fall"|"water"|"medicine"|"fine"}`
- `POST /api/voice` — audio upload, returns transcription + spoken response
- `GET /api/alerts?limit=50` — recent alerts JSON
- `POST /api/ack/<id>` — acknowledge alert
- `GET /api/stats` — 24h alert counts and activity-by-hour

## SocketIO Events
| Event | Direction | Payload |
|---|---|---|
| `status` | server → caregiver | `{risk, last_motion_ago, hr_sim, inactive}` |
| `alert` | server → both | `{id, type, message, timestamp}` |
| `ack` | server → elder | `{alert_id}` |

## Remote Access
ngrok started as subprocess in `app.py` on boot, public URL printed to console. No extra config for demo.
