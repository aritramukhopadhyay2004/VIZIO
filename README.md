# VIZIO — AI-Powered Real-Time CCTV Monitoring & Automated Attendance Intelligence System

> **See Everyone. Track Anyone. Know Everything.**  
> Built by **Team MAVERICKS** | Lead Developer: Aritra Mukhopadhyay (B.Tech CSE AIML)

---

## 📌 Executive Summary

**VIZIO** transforms passive CCTV surveillance infrastructure into an active, intelligent monitoring and attendance automation platform. It operates in two parallel modes simultaneously, sharing the same camera feed, recognition model, and database:

1. **Mode 1 — Silent Crowd Monitoring**: Continuous background face detection using YOLOv8-face / MTCNN across every frame. Individuals are silently tracked without cluttering the screen. When an operator scrolls the mouse wheel over a subject, the system triggers a **2.5x zoom**, enhances the cropped face via **Real-ESRGAN**, runs **Silent-Face liveness anti-spoofing**, extracts **512-dim ArcFace embeddings**, and pins an interactive identity profile card on screen. Unrecognized intruders automatically trigger a red alert card and immediate admin notification email.
2. **Mode 2 — Automated Attendance Engine**: Automatically logs first-entry timestamps on camera detection, evaluates arrival against configurable session start (`09:00`) and late cutoff (`09:15`) times, calculates delay gaps for late arrivals, and runs an **APScheduler** end-of-session (`17:00`) batch job to dispatch absence notifications — completely without human intervention.

---

## 🛠️ System Architecture

The project follows a clean 4-layer modular architecture:

```
VIZIO/
├── config/
│   ├── __init__.py
│   └── config.py              # Central settings (Camera, Schedule, Thresholds, DB URIs)
├── data/
│   ├── raw/                   # Enrolled photos per person
│   ├── augmented/             # CCTV Albumentations augmented data
│   ├── embeddings/            # 512-dim ArcFace vectors (embeddings.json & FAISS index)
│   └── test/                  # Benchmarking dataset
├── models/
│   ├── arcface/               # vizio_arcface.onnx + PyTorch model weights
│   ├── yolov8/                # YOLOv8-face detection weights
│   ├── liveness/               # Silent-Face anti-spoofing model
│   └── esrgan/                # Real-ESRGAN face crop super-resolution
├── src/
│   ├── detection/             # Silent crowd face detection & mouse scroll-zoom logic
│   ├── recognition/           # ArcFace embedding extraction, liveness & FAISS matcher
│   ├── attendance/            # Decision matrix, time-gap calculator & APScheduler batch
│   ├── email_engine/          # Jinja2 HTML email templates & SMTP dispatcher
│   ├── database/             # MongoDB + PostgreSQL + SQLite hybrid manager
│   ├── api/                   # FastAPI REST backend & WebSocket streaming
│   └── ui/                    # Dashboard UI & PyQt5 pinned overlay HUD
├── docker/
│   ├── Dockerfile
│   └── docker-compose.yml     # Multi-container deployment (FastAPI + Mongo + Postgres)
├── reports/csv/               # Exported daily attendance CSV reports
├── tests/                     # Unit and integration test suite
├── verify.py                  # Environment diagnostic script
├── main.py                    # VIZIO system entry point
├── requirements.txt           # CPU dependencies
└── requirements-gpu.txt       # GPU dependencies
```

---

## 🚀 Key Features

* **Scroll-to-Identify Interaction**: Selective identification triggered by operator mouse-scroll (2.5x threshold). Privacy-respecting, operator-first design.
* **Pinned Profile Cards with Live CRUD**: Cards lock on screen even after the subject leaves the camera frame. Admin can add (`+ Add Field`) or remove (`- Del Field`) profile fields in real-time without restarting the system.
* **Anti-Spoofing Liveness Check (Silent-Face)**: Rejects photos, video replays, and presentation attacks before recognition.
* **Real-ESRGAN Super-Resolution**: Restores fine facial features on zoomed low-resolution CCTV crops.
* **Automated 3-State Email Automation**: Present, Late (with exact minute gap), Absent, and Outsider Security Alert emails sent automatically via Jinja2 templates.
* **FAISS Fast Similarity Search**: Millisecond cosine similarity lookup across thousands of 512-dim face embeddings.

---

## ⚡ Quick Start

### 1. Diagnostic Environment Check
```bash
python verify.py
```

### 2. Run Unit Tests
```bash
python -m unittest tests/test_vizio.py
```

### 3. Launch VIZIO Backend & Dashboard
```bash
python main.py
```
* **Web Dashboard**: Open `http://127.0.0.1:8000` in your browser.
* **API Documentation**: Open `http://127.0.0.1:8000/docs`.

### 4. Docker Deployment
```bash
docker-compose -f docker/docker-compose.yml up --build
```

---

## 🎨 StitchMCP UI Interface Consultation

Front-end interfaces designed in **StitchMCP** under Project **`10658903877099529644`**:
1. **Live CCTV Operator HUD (`354718c4d9214b3d99a31fadfd75ae07`)**: Dark mode glassmorphism HUD featuring silent face tracking, 2.5x scroll zoom reticle, pinned profile card with live CRUD, and red intruder alert card.
2. **Attendance Engine Dashboard (`3a0a3292e3c449e88185d8057e466c2e`)**: KPI stats (Enrolled, Present, Late, Absent, Outsider Alerts), live logs table, session timeline (`09:00 - 17:00`), and CSV report export.

---

## 👤 Author & Credits

* **Team**: MAVERICKS
* **Lead Developer**: Aritra Mukhopadhyay, Soumadip Kumbhakar
* **Branch**: B.Tech CSE (Artificial Intelligence & Machine Learning)
* **Contact**: mukhopadhyayaritra635@gmail.com 
* **Date**: August 2026
