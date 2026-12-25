from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


class Student(db.Model):
    """Student model"""
    __tablename__ = 'students'
    
    id = db.Column(db.Integer, primary_key=True)
    uid = db.Column(db.String(50), unique=True, nullable=False, index=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=True)
    school = db.Column(db.String(120), nullable=True)
    department = db.Column(db.String(100), nullable=True)
    class_name = db.Column(db.String(50), nullable=True)
    batch = db.Column(db.String(50), nullable=True)
    course_duration = db.Column(db.String(50), nullable=True)
    section = db.Column(db.String(20), nullable=True)
    status = db.Column(db.String(20), default='active')  # active, inactive, graduated
    password_hash = db.Column(db.String(255), nullable=True)  # Student portal password
    embedding = db.Column(db.LargeBinary, nullable=True)  # Serialized 512-D float32 primary vector
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    attendance_records = db.relationship('Attendance', backref='student', lazy=True, cascade='all, delete-orphan')
    face_embeddings = db.relationship('StudentEmbedding', backref='student', lazy=True, cascade='all, delete-orphan')
    
    def set_password(self, password):
        """Hash and set student portal password"""
        self.password_hash = generate_password_hash(password) if password else None

    def check_password(self, password):
        """Verify student portal password"""
        if not self.password_hash or not password:
            return False
        return check_password_hash(self.password_hash, password)

    def set_embedding(self, vector_np):
        """Serialize primary 512-D vector"""
        import pickle
        import numpy as np
        if vector_np is None:
            self.embedding = None
            return
        vector_clean = np.array(vector_np, dtype=np.float32)
        self.embedding = pickle.dumps(vector_clean)

    def get_embedding(self):
        """Deserialize primary 512-D vector"""
        import pickle
        import numpy as np
        if not self.embedding:
            return None
        return pickle.loads(self.embedding)
        
    def calculate_status(self, current_date=None):
        """
        Calculate if student is 'active' or 'graduated' (passed out) based on batch and course_duration.
        """
        if current_date is None:
            from datetime import date
            current_date = date.today()
        elif hasattr(current_date, 'date'):
            current_date = current_date.date()

        if self.status == 'inactive':
            return 'inactive'

        start_year = None
        end_year = None

        batch_str = (self.batch or '').strip()
        if '-' in batch_str:
            parts = batch_str.split('-')
            try:
                start_year = int(parts[0].strip())
                end_str = parts[1].strip()
                if len(end_str) == 2:
                    end_year = 2000 + int(end_str)
                else:
                    end_year = int(end_str)
            except ValueError:
                pass
        elif batch_str.isdigit():
            try:
                start_year = int(batch_str)
            except ValueError:
                pass

        if end_year is None and start_year is not None:
            duration_str = (self.course_duration or '').strip()
            import re
            numbers = re.findall(r'\d+', duration_str)
            if numbers:
                duration_years = int(numbers[0])
                end_year = start_year + duration_years
            else:
                end_year = start_year + 4

        if end_year is not None:
            from datetime import date
            graduation_cutoff = date(end_year, 6, 30)
            if current_date > graduation_cutoff:
                return 'graduated'
            else:
                return 'active'

        return self.status or 'active'

    @property
    def computed_status(self):
        return self.calculate_status()

    @property
    def is_passed_out(self):
        return self.calculate_status() in ['graduated', 'passed out']

    def __repr__(self):
        return f'<Student {self.uid} - {self.name} ({self.computed_status})>'


class StudentEmbedding(db.Model):
    """Student face embedding vector storage (supports multi-angle samples)"""
    __tablename__ = 'student_embeddings'
    
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False, index=True)
    sample_tag = db.Column(db.String(50), default='front')  # e.g., 'front', 'left', 'right', 'smiling', 'classroom'
    embedding = db.Column(db.LargeBinary, nullable=False)  # Serialized 512-D numpy vector
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def set_vector(self, vector_np):
        """Serialize numpy float32 512-D vector to bytes"""
        import pickle
        import numpy as np
        vector_clean = np.array(vector_np, dtype=np.float32)
        self.embedding = pickle.dumps(vector_clean)
        
    def get_vector(self):
        """Deserialize bytes to numpy float32 vector"""
        import pickle
        import numpy as np
        if not self.embedding:
            return None
        return pickle.loads(self.embedding)
        
    def __repr__(self):
        return f'<StudentEmbedding student_id={self.student_id} tag={self.sample_tag}>'



class Attendance(db.Model):
    """Attendance model"""
    __tablename__ = 'attendance'
    
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False, index=True)
    date = db.Column(db.Date, nullable=False, index=True)
    period = db.Column(db.Integer, nullable=False)  # 1-6
    status = db.Column(db.String(20), default='unknown')  # present, absent, leave, unknown
    confidence = db.Column(db.Float, nullable=True)  # Confidence from facial recognition (0-100)
    recorded_by = db.Column(db.String(20), default='system')  # 'system' for auto, or admin username
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    __table_args__ = (
        db.UniqueConstraint('student_id', 'date', 'period', name='unique_attendance'),
        db.Index('idx_date_period', 'date', 'period'),
    )
    
    def __repr__(self):
        return f'<Attendance {self.student_id} - {self.date} - Period {self.period}: {self.status}>'


class AdminUser(db.Model):
    """Admin user model"""
    __tablename__ = 'admin_users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), nullable=True)
    password_hash = db.Column(db.String(255), nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    role = db.Column(db.String(20), default='admin')  # admin, super_admin
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    logs = db.relationship('AdminLog', backref='admin', lazy=True, cascade='all, delete-orphan')
    
    def set_password(self, password):
        """Hash and set password"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Verify password"""
        return check_password_hash(self.password_hash, password)
    
    def __repr__(self):
        return f'<AdminUser {self.username}>'


class AdminLog(db.Model):
    """Admin action log for audit trail"""
    __tablename__ = 'admin_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    admin_id = db.Column(db.Integer, db.ForeignKey('admin_users.id'), nullable=False, index=True)
    action = db.Column(db.String(100), nullable=False)  # 'edit_attendance', 'bulk_import', etc.
    entity_type = db.Column(db.String(50))  # 'attendance', 'student', etc.
    entity_id = db.Column(db.Integer)  # ID of the affected entity
    old_value = db.Column(db.Text)  # Previous value
    new_value = db.Column(db.Text)  # New value
    details = db.Column(db.Text)  # Additional details
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    def __repr__(self):
        return f'<AdminLog {self.admin_id} - {self.action} - {self.created_at}>'


class AcademicCalendar(db.Model):
    """Academic calendar for holidays/special dates"""
    __tablename__ = 'academic_calendar'
    
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, unique=True, nullable=False, index=True)
    event_type = db.Column(db.String(50))  # 'holiday', 'exam', 'parent_meeting', etc.
    description = db.Column(db.String(255))
    is_attendance_required = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<AcademicCalendar {self.date} - {self.event_type}>'


class RoutineSlot(db.Model):
    """Routine Slot / Class Period model for customizable schedule"""
    __tablename__ = 'routine_slots'
    
    id = db.Column(db.Integer, primary_key=True)
    period_number = db.Column(db.Integer, unique=True, nullable=False, index=True)
    name = db.Column(db.String(50), nullable=False)
    start_time = db.Column(db.String(10), nullable=False)  # HH:MM format
    end_time = db.Column(db.String(10), nullable=False)    # HH:MM format
    is_recess = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<RoutineSlot Period {self.period_number}: {self.name} ({self.start_time}-{self.end_time})>'


class Holiday(db.Model):
    """Academic calendar holiday model"""
    __tablename__ = 'holidays'

    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, unique=True, nullable=False, index=True)
    title = db.Column(db.String(120), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Holiday {self.date}: {self.title}>'


class ClassRoutine(db.Model):
    """Weekly Odd/Even Semester Class Routine per School, Department, Class, and Semester"""
    __tablename__ = 'class_routines'

    id = db.Column(db.Integer, primary_key=True)
    school = db.Column(db.String(120), nullable=False, index=True)
    department = db.Column(db.String(100), nullable=False, index=True)
    class_name = db.Column(db.String(120), nullable=False, index=True)
    semester = db.Column(db.Integer, nullable=False, default=1)
    session = db.Column(db.String(30), nullable=False, default='June-December')
    day_of_week = db.Column(db.String(10), nullable=False)  # Mon..Sat
    period_number = db.Column(db.Integer, nullable=False)    # 1..6
    subject = db.Column(db.String(150), nullable=False)
    is_practical = db.Column(db.Boolean, default=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (
        db.UniqueConstraint('school', 'department', 'class_name', 'semester', 'day_of_week', 'period_number', name='unique_class_routine_slot'),
    )


class HodEmail(db.Model):
    """HOD Email assignment per School, Department, and Class"""
    __tablename__ = 'hod_emails'

    id = db.Column(db.Integer, primary_key=True)
    school = db.Column(db.String(120), nullable=False, index=True)
    department = db.Column(db.String(100), nullable=False, index=True)
    class_name = db.Column(db.String(120), nullable=False, index=True)
    hod_name = db.Column(db.String(100), nullable=True)
    hod_email = db.Column(db.String(150), nullable=False, default='redranger4004@gmail.com')
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (
        db.UniqueConstraint('school', 'department', 'class_name', name='unique_hod_class'),
    )


class EmailSettings(db.Model):
    """SMTP & Weekly Report Automation Settings"""
    __tablename__ = 'email_settings'

    id = db.Column(db.Integer, primary_key=True)
    smtp_server = db.Column(db.String(120), default='smtp.gmail.com')
    smtp_port = db.Column(db.Integer, default=587)
    smtp_username = db.Column(db.String(150), default='')
    smtp_password = db.Column(db.String(255), default='')
    default_hod_email = db.Column(db.String(150), default='redranger4004@gmail.com')
    enable_alerts = db.Column(db.Boolean, default=True)
    last_weekly_sent_date = db.Column(db.Date, nullable=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class KnowledgeDocument(db.Model):
    """Admin-uploaded OCR/RAG Knowledge Document (Policy, Holiday, User Guide, Routine)"""
    __tablename__ = 'knowledge_documents'

    id = db.Column(db.Integer, primary_key=True)
    category = db.Column(db.String(40), nullable=False, index=True)  # policy, holiday, user_guide, routine
    title = db.Column(db.String(200), nullable=False)
    filename = db.Column(db.String(200), nullable=False)
    school = db.Column(db.String(120), nullable=True)
    department = db.Column(db.String(100), nullable=True)
    class_name = db.Column(db.String(120), nullable=True)
    semester = db.Column(db.Integer, nullable=True)
    content_text = db.Column(db.Text, nullable=False)
    uploaded_by = db.Column(db.String(50), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    chunks = db.relationship('KnowledgeChunk', backref='document', lazy=True, cascade='all, delete-orphan')


class KnowledgeChunk(db.Model):
    """Chunked text passages for Admin RAG retrieval"""
    __tablename__ = 'knowledge_chunks'

    id = db.Column(db.Integer, primary_key=True)
    document_id = db.Column(db.Integer, db.ForeignKey('knowledge_documents.id'), nullable=False, index=True)
    category = db.Column(db.String(40), nullable=False, index=True)
    chunk_index = db.Column(db.Integer, nullable=False)
    chunk_text = db.Column(db.Text, nullable=False)


def init_db(app):
    """Initialize database and seed default routine slots"""
    db.init_app(app)
    with app.app_context():
        db.create_all()
        try:
            from sqlalchemy import text
            cols = [row[1] for row in db.session.execute(text("PRAGMA table_info(students)")).fetchall()]
            if 'password_hash' not in cols:
                db.session.execute(text("ALTER TABLE students ADD COLUMN password_hash VARCHAR(255)"))
                db.session.commit()
            if 'school' not in cols:
                db.session.execute(text("ALTER TABLE students ADD COLUMN school VARCHAR(120)"))
                db.session.commit()
        except Exception as e:
            print(f"[DB] Migration note: {e}")
        seed_default_routine_slots()


def seed_default_routine_slots():
    """Seed initial default routine slots if table is empty"""
    try:
        if RoutineSlot.query.count() == 0:
            default_slots = [
                RoutineSlot(period_number=1, name='Period 1', start_time='09:30', end_time='10:30', is_recess=False),
                RoutineSlot(period_number=2, name='Period 2', start_time='10:30', end_time='11:30', is_recess=False),
                RoutineSlot(period_number=3, name='Period 3', start_time='11:30', end_time='12:30', is_recess=False),
                RoutineSlot(period_number=4, name='Recess', start_time='12:30', end_time='14:10', is_recess=True),
                RoutineSlot(period_number=5, name='Period 4', start_time='14:10', end_time='15:10', is_recess=False),
                RoutineSlot(period_number=6, name='Period 5', start_time='15:10', end_time='16:10', is_recess=False),
                RoutineSlot(period_number=7, name='Period 6', start_time='16:10', end_time='17:10', is_recess=False),
            ]
            db.session.add_all(default_slots)
            db.session.commit()
            print("[DB] Default routine slots seeded successfully.")
    except Exception as e:
        print(f"[DB] Routine slots seed note: {e}")

