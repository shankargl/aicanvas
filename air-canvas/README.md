# Air Canvas

A virtual hand writing board — draw in the air using your finger, powered by computer vision and a real-time WebSocket pipeline.

## Features

- **Air Drawing** — Use your index finger as a pen to draw in the air
- **Gesture Controls** — Switch tools, clear canvas, undo, save, and more
- **AI Shape Recognition** — Detects basic geometric shapes from your drawings
- **Real-time Feedback** — Live video feed with fingertip cursor overlay
- **WebSocket Architecture** — Low-latency communication between frontend and backend

## Gestures

| Gesture | Action |
|---------|--------|
| Index finger up | Pen mode (draw) |
| Index finger down | Idle (stop drawing) |
| Fist | Eraser mode |
| Open palm (hold 1.5s) | Clear canvas |
| Victory (✌️) | Undo last stroke |
| Thumbs up (👍) | Save drawing |
| Three fingers | New canvas |
| Pinch | Color picker |

## Tech Stack

- **Backend** — Python, FastAPI, OpenCV, MediaPipe, WebSockets
- **Frontend** — HTML, CSS, Vanilla JS, Canvas API
- **AI** — Shape recognition via contour analysis and RDP simplification

## Getting Started

### Prerequisites

- Python 3.11+
- A webcam

### Setup

```bash
# Create virtual environment and install dependencies
scripts\setup.bat
```

### Run

```bash
scripts\run_dev.bat
```

Then open `http://localhost:8000` in your browser.

## Project Structure

```
air-canvas/
├── backend/
│   ├── api/          # REST endpoints
│   ├── config/       # Application settings
│   ├── cv/           # Camera, detection, gesture recognition, tracking
│   ├── models/       # Data models
│   ├── services/     # Business logic
│   ├── utils/        # Geometry, filters, logging, feature extraction
│   ├── websocket/    # WebSocket handler & connection manager
│   └── main.py       # FastAPI app entry point
├── frontend/
│   ├── css/          # Stylesheets
│   ├── js/           # Canvas rendering, gesture interpreter, UI, WebSocket client
│   └── index.html    # Single-page application
├── scripts/          # Setup and run scripts
├── tests/            # Test suite
└── captures/         # Saved drawings
```

## API

- `GET /` — Serves the frontend SPA
- `WS /ws` — WebSocket endpoint for real-time communication
- `POST /api/save` — Save the current canvas
- `POST /api/recognize` — Recognize shapes from drawing data
