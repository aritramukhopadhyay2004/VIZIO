# VIZIO — AI-Powered Real-Time CCTV Monitoring & Automated Attendance Intelligence System

> **See Everyone. Track Anyone. Know Everything.**  
> Built by **Team MAVERICKS**

---

## 📌 Overview

**VIZIO** is a unified real-time CCTV facial recognition and academic attendance management platform. It combines an AI-powered surveillance & recognition engine with a full-featured web dashboard for students, faculty, and administrators:

1. **AI Surveillance & Recognition Engine (`main.py` / FastAPI on port `8000`)**:
   - **Silent Crowd Monitoring**: Continuous background face detection (YOLOv8-face / MTCNN) across live webcam or RTSP camera feeds.
   - **Scroll-to-Identify (2.5x Zoom)**: Zooming in on a subject triggers **Real-ESRGAN** super-resolution, **Silent-Face** liveness anti-spoofing, **512-dim ArcFace** embedding extraction, and **FAISS** cosine-similarity matching.
   - **Pinned Identity Cards & Intruder Alerts**: Locks identity profile cards on screen with live field CRUD (`POST /api/profiles/{id}/fields`, `DELETE /api/profiles/{id}/fields/{name}`), while unrecognized faces trigger security alerts.
   - **Automated Attendance & Scheduler**: Evaluates first-entry timestamps against `SESSION_START` (`09:00`) and `LATE_CUTOFF` (`09:15`), and runs an **APScheduler** end-of-session (`17:00`) job to mark absences and dispatch notifications.

2. **Web Attendance & Academic Dashboard (`app.py` / Flask on port `5000`)**:
   - **Live Camera HUD (`/dashboard`, `/video_feed`)**: Real-time video stream with detected identity cards, attendance feed, and CSV report export.
   - **Public Attendance Viewer (`/attendance`, `/student/<uid>/attendance`)**: 6-period daily grid (`09:30–17:10` with `12:30–14:10` recess) and per-student attendance history.
   - **Student Portal (`/student/login`, `/student/portal`)**: Authenticated student self-service portal for viewing personal attendance records and schedules.
   - **Admin Panel (`/admin/*`)**:
     - Attendance grid editing with audit trail logging (`/admin/dashboard`)
     - Student management & password setup (`/admin/students`)
     - TNU Academic Structure & Class Routine management (`/admin/routine`, `tnu_academics.py`, `tnu_routines.py`)
     - Holiday calendar management (`/admin/holidays`)
     - Bulk Excel/CSV import & export (`/admin/import`, `/admin/export`)
     - HOD email configuration & automated weekly/status email reports (`/admin/hod-emails`, `/admin/reports/send-weekly`, `email_automation.py`)
   - **Security-Hardened Admin OCR & RAG Engine (`/admin/rag`, `/admin/rag/chat`, `rag_ocr_engine.py`)**:
     - Extracts text from images (`RapidOCR`), PDFs (`pypdf`), CSV, XLSX, TXT, and MD files.
     - Automatically updates `ClassRoutine` and `Holiday` tables from uploaded documents.
     - TF-IDF grounded RAG Q&A with prompt-injection blocking and secret/PII redaction.

---

## 🛠️ Project Structure

```text
VIZIO/
├── app.py                        # Flask web dashboard, student portal, admin & RAG routes
├── main.py                       # FastAPI & APScheduler surveillance entry point
├── config/
│   └── config.py                 # Central configuration (camera, thresholds, schedules, DB URIs)
├── config.py                     # Root config wrapper
├── database.py                   # SQLAlchemy models (Students, Attendance, Routines, Holidays, RAG, Logs)
├── auth.py                       # Admin & student authentication helpers
├── utils.py                      # Period scheduling & helper utilities
├── tnu_academics.py              # TNU department, course, and academic structure definitions
├── tnu_routines.py               # TNU timetable & routine management
├── rag_ocr_engine.py             # RapidOCR + PDF/tabular extraction + grounded TF-IDF RAG Q&A
├── email_automation.py           # Automated email alerts and weekly reports
├── automated_attendance.py       # Standalone camera attendance script
├── integration_helper.py         # Bridge between face recognition and SQLAlchemy DB
├── migrate_data.py               # Database initialization & migration script
├── setup_admin.py                # Admin user creation utility
├── src/
│   ├── api/api.py                # FastAPI REST endpoints & MJPEG/WebSocket streaming
│   ├── attendance/               # Attendance engine & APScheduler batch jobs
│   ├── database/                 # MongoDB + PostgreSQL + SQLite hybrid manager
│   ├── detection/                # YOLOv8 face detector
│   ├── recognition/              # ArcFace engine, Real-ESRGAN enhancer, Silent-Face liveness
│   ├── email_engine/             # Jinja2 HTML email templates & SMTP dispatcher
│   └── ui/                       # Dashboard & PyQt5 HUD overlay
├── templates/                    # Jinja2 HTML templates (dashboard, admin, student portal, emails)
├── static/                       # CSS stylesheets
├── enrollment/                   # Student face enrollment scripts
├── data/                         # Embeddings (embeddings.json) & local SQLite DB
├── docker/
│   ├── Dockerfile
│   └── docker-compose.yml        # Multi-container deployment
├── reports/csv/                  # Exported daily CSV attendance reports
├── tests/                        # Unit and integration tests
├── requirements.txt              # CPU dependencies
├── requirements-gpu.txt          # GPU dependencies
├── run.bat / run.sh              # Quick-start launch scripts
└── verify.py                     # Environment diagnostic script
```

---

## ⚡ Quick Start

### 1. Environment Check & Dependencies
```bash
pip install -r requirements.txt
python verify.py
```
*(For GPU acceleration, use `pip install -r requirements-gpu.txt`.)*

### 2. Initialize Database & Admin Account
```bash
python migrate_data.py
python setup_admin.py
```

### 3. Run the Application

**Option A — Web Attendance & Academic Dashboard (Flask, port `5000`)**
- Windows: double-click `run.bat` or run:
  ```bash
  python app.py
  ```
- Linux/macOS:
  ```bash
  ./run.sh
  ```
- Open `http://localhost:5000` (Public viewer: `/attendance`, Admin: `/admin/login`, Student: `/student/login`).

**Option B — AI Surveillance & FastAPI Backend (port `8000`)**
```bash
python main.py
```
- Dashboard: `http://127.0.0.1:8000`
- Interactive API Docs: `http://127.0.0.1:8000/docs`

**Option C — Docker Deployment**
```bash
docker-compose -f docker/docker-compose.yml up --build
```

---

## ⚙️ Configuration

Create a `.env` file in the project root (ignored by git) to override defaults in `config/config.py`:

- `SECRET_KEY`: Flask session secret key
- `SQLALCHEMY_DATABASE_URI`: Database connection URI (defaults to `instance/attendance.db`)
- `CAMERA_SOURCE`: `0` for default webcam or an `rtsp://...` URL
- `FRAME_WIDTH`, `FRAME_HEIGHT`, `FPS`: Camera stream resolution and frame rate
- `ZOOM_TRIGGER_THRESHOLD`: Scroll-zoom threshold (default `2.5`)
- `DETECTION_CONFIDENCE`, `CONFIDENCE_THRESHOLD`: Detection & cosine similarity thresholds (`0.5`, `0.75`)
- `SESSION_START`, `LATE_CUTOFF`, `SESSION_END`: Attendance window (`09:00`, `09:15`, `17:00`)

---

## 🧪 Testing

```bash
python -m unittest discover -s tests
```

---

## 👤 Author & Credits

* **Team**: MAVERICKS
* **Lead Developer**: Aritra Mukhopadhyay, Soumadip Kumbhakar
* **Branch**: B.Tech CSE (Artificial Intelligence & Machine Learning)
* **Contact**: mukhopadhyayaritra635@gmail.com
