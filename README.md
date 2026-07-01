# 🎨 Air Canvas – Virtual Hand Writing Board

Write, draw, and interact with your computer using only your hand gestures.

Air Canvas is a real-time computer vision web application that tracks the user's hand through a webcam and allows them to write or draw in the air using their index finger. The movement is rendered instantly on a virtual canvas, creating a touchless drawing experience.

---

## 🚀 Features

### Core Features

* 📷 Real-time webcam access
* ✋ Hand detection using MediaPipe
* ☝️ Index finger tracking
* ✍️ Air writing and drawing
* 🎨 Multiple brush colors
* 📏 Adjustable brush size
* 🩹 Eraser tool
* 🗑️ Clear canvas
* 💾 Save drawing as PNG
* ↩️ Undo / Redo
* 🖥️ Responsive web interface
* ⚡ Smooth drawing with reduced jitter
* 🚀 High-performance real-time rendering

### Planned AI Features

* 🧠 Handwriting recognition
* 🔺 Shape recognition
* 📝 Convert handwritten text to digital text
* 🤖 Gesture-based commands
* ☁️ Cloud synchronization (future)
* 👥 Multi-user collaborative drawing

---

## 🛠️ Tech Stack

### Frontend

* HTML5
* CSS3
* JavaScript
* HTML Canvas API

### Backend

* Python
* FastAPI
* WebSockets

### Computer Vision

* OpenCV
* MediaPipe Hands
* NumPy

### Development Tools

* Visual Studio Code
* Git
* GitHub

---

## 📂 Project Structure

```text
AirCanvas/
│
├── backend/
│   ├── api/
│   ├── websocket/
│   ├── utils/
│   └── main.py
│
├── cv/
│   ├── hand_tracker.py
│   ├── drawing_engine.py
│   ├── gesture_controller.py
│   └── smoothing.py
│
├── frontend/
│   ├── static/
│   │   ├── css/
│   │   ├── js/
│   │   └── images/
│   │
│   └── templates/
│       └── index.html
│
├── assets/
├── models/
├── requirements.txt
├── README.md
├── .gitignore
└── LICENSE
```

---

## ⚙️ Installation

### Clone the repository

```bash
git clone https://github.com/your-username/AirCanvas.git

cd AirCanvas
```

### Create a virtual environment

```bash
python -m venv venv
```

### Activate the virtual environment

**Windows**

```bash
venv\Scripts\activate
```

**Linux / macOS**

```bash
source venv/bin/activate
```

### Install dependencies

```bash
pip install -r requirements.txt
```

### Start the application

```bash
uvicorn backend.main:app --reload
```

Open your browser and visit:

```
http://127.0.0.1:8000
```

---

## 📦 Dependencies

* FastAPI
* Uvicorn
* OpenCV
* MediaPipe
* NumPy
* Pillow
* Jinja2
* WebSockets
* Python Multipart

---

## 🧠 How It Works

1. The webcam captures live video.
2. MediaPipe detects the user's hand.
3. The index fingertip coordinates are extracted.
4. OpenCV processes and smooths the movement.
5. The Canvas API renders the drawing in real time.
6. Gestures trigger actions such as erase, save, undo, and clear.

---

## 🎮 Planned Gesture Controls

| Gesture       | Action        |
| ------------- | ------------- |
| Index Finger  | Draw          |
| Open Palm     | Pause Drawing |
| Closed Fist   | Eraser        |
| Victory Sign  | Undo          |
| Thumb Up      | Save Canvas   |
| Three Fingers | New Canvas    |

---

## 🗺️ Development Roadmap

* [x] Project setup
* [ ] Webcam integration
* [ ] Hand detection
* [ ] Finger tracking
* [ ] Drawing engine
* [ ] Brush controls
* [ ] Eraser
* [ ] Color picker
* [ ] Save drawing
* [ ] Gesture controls
* [ ] Handwriting recognition
* [ ] Shape detection
* [ ] Performance optimization
* [ ] Docker support
* [ ] Cloud deployment

---

## 📸 Screenshots

Screenshots and demo GIFs will be added after implementation.

---

## 🎯 Future Improvements

* Multi-hand support
* Real-time collaboration
* OCR for handwritten notes
* AI-powered shape correction
* Dark mode
* Mobile support
* Cloud backup
* Drawing replay
* Voice commands
* Offline desktop version

---

## 🤝 Contributing

Contributions are welcome.

1. Fork the repository.
2. Create a new feature branch.
3. Commit your changes.
4. Push the branch.
5. Open a Pull Request.

---

## 📄 License

This project is licensed under the MIT License.

---

## 👨‍💻 Author

**Shankar G L**

Computer Science Engineering Student

Passionate about Artificial Intelligence, Computer Vision, Full Stack Development, and building real-world software projects.

---

⭐ If you found this project useful, consider giving it a star on GitHub!

