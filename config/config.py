import os
from pathlib import Path
from datetime import timedelta
from dotenv import load_dotenv

# Load environment variables from .env file if available
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

class Config:
    """VIZIO Central Configuration Settings"""
    PROJECT_NAME = "VIZIO"
    SYSTEM_TITLE = "AI-Powered Real-Time CCTV Monitoring & Automated Attendance System"
    VERSION = "1.0.0"
    
    # -------------------------------------------------------------------------
    # Flask & Web Dashboard Settings
    # -------------------------------------------------------------------------
    SECRET_KEY = os.getenv("SECRET_KEY", "vizio_secret_key_super_secure_2026")
    SQLALCHEMY_DATABASE_URI = os.getenv("SQLALCHEMY_DATABASE_URI", f"sqlite:///{BASE_DIR / 'instance' / 'attendance.db'}")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    PERMANENT_SESSION_LIFETIME = timedelta(seconds=7200) if 'timedelta' in globals() else 7200
    
    CLASS_SCHEDULE = {
        1: {'start': '09:30', 'end': '10:30', 'name': 'Period 1'},
        2: {'start': '10:30', 'end': '11:30', 'name': 'Period 2'},
        3: {'start': '11:30', 'end': '12:30', 'name': 'Period 3'},
        4: {'start': '14:10', 'end': '15:10', 'name': 'Period 4'},
        5: {'start': '15:10', 'end': '16:10', 'name': 'Period 5'},
        6: {'start': '16:10', 'end': '17:10', 'name': 'Period 6'},
    }
    RECESS_START = "12:30"
    RECESS_END = "14:10"
    ATTENDANCE_STATUS = ['present', 'absent', 'leave', 'unknown']
    
    # -------------------------------------------------------------------------
    # Camera & Video Stream Settings
    # -------------------------------------------------------------------------
    # 0 = Default Webcam, or RTSP Stream URL e.g. "rtsp://admin:pass@192.168.1.100:554/stream"
    CAMERA_SOURCE = os.getenv("CAMERA_SOURCE", "0")
    FRAME_WIDTH = int(os.getenv("FRAME_WIDTH", "1280"))
    FRAME_HEIGHT = int(os.getenv("FRAME_HEIGHT", "720"))
    FPS = int(os.getenv("FPS", "30"))
    
    # -------------------------------------------------------------------------
    # Detection & Zoom Trigger Parameters
    # -------------------------------------------------------------------------
    # Mouse scroll-wheel zoom threshold to trigger recognition (Section 12)
    ZOOM_TRIGGER_THRESHOLD = float(os.getenv("ZOOM_TRIGGER_THRESHOLD", "2.5"))
    DETECTION_CONFIDENCE = float(os.getenv("DETECTION_CONFIDENCE", "0.5"))
    # Minimum Cosine Similarity to confirm face identity (Section 12)
    CONFIDENCE_THRESHOLD = float(os.getenv("CONFIDENCE_THRESHOLD", "0.75"))
    
    # -------------------------------------------------------------------------
    # Attendance Engine Schedule Parameters
    # -------------------------------------------------------------------------
    SESSION_START = os.getenv("SESSION_START", "09:00")  # HH:MM session start time
    LATE_CUTOFF = os.getenv("LATE_CUTOFF", "09:15")      # HH:MM late arrival threshold
    SESSION_END = os.getenv("SESSION_END", "17:00")      # HH:MM absent auto-scheduler trigger time
    
    # -------------------------------------------------------------------------
    # Database Settings
    # -------------------------------------------------------------------------
    MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
    MONGO_DB = os.getenv("MONGO_DB", "vizio_db")
    POSTGRES_URI = os.getenv("POSTGRES_URI", "postgresql://user:password@localhost/vizio_attendance")
    SQLITE_DB_PATH = str(BASE_DIR / "data" / "vizio_local.db")
    
    # Vector Search & Embeddings
    EMBEDDING_DIM = 512
    EMBEDDING_PATH = str(BASE_DIR / "data" / "embeddings" / "embeddings.json")
    FAISS_INDEX_PATH = str(BASE_DIR / "data" / "embeddings" / "vizio_faiss.index")
    
    # -------------------------------------------------------------------------
    # Model Weights Paths
    # -------------------------------------------------------------------------
    ARCFACE_MODEL_PATH = os.getenv("MODEL_PATH", str(BASE_DIR / "models" / "arcface" / "vizio_arcface.onnx"))
    YOLO_MODEL_PATH = str(BASE_DIR / "models" / "yolov8" / "yolov8n-face.pt")
    LIVENESS_MODEL_PATH = str(BASE_DIR / "models" / "liveness" / "silent_face.onnx")
    ESRGAN_MODEL_PATH = str(BASE_DIR / "models" / "esrgan" / "RealESRGAN_x4plus.pth")
    
    # -------------------------------------------------------------------------
    # Email Automation & SMTP Settings
    # -------------------------------------------------------------------------
    SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
    SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
    SMTP_USERNAME = os.getenv("SMTP_USERNAME", "notifications@vizio-ai.com")
    SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
    ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "admin@vizio-ai.com")
    SENDGRID_API_KEY = os.getenv("SENDGRID_API_KEY", "")
    ENABLE_EMAIL_ALERTS = os.getenv("ENABLE_EMAIL_ALERTS", "False").lower() in ("true", "1", "yes")
    
    # -------------------------------------------------------------------------
    # Paths & Directories
    # -------------------------------------------------------------------------
    BASE_DIR = BASE_DIR
    DATA_RAW_DIR = BASE_DIR / "data" / "raw"
    DATA_AUGMENTED_DIR = BASE_DIR / "data" / "augmented"
    DATA_EMBEDDINGS_DIR = BASE_DIR / "data" / "embeddings"
    REPORTS_CSV_DIR = BASE_DIR / "reports" / "csv"
    LOGS_DIR = BASE_DIR / "logs"

# Default config instance
config = Config()
