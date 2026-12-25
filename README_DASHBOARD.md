# 📚 Attendance Management Dashboard

A comprehensive web-based attendance management system with facial recognition integration. Perfect for schools and classrooms managing 6-period daily schedules with recess breaks.

**Features:**

- ✅ Real-time attendance viewing by date
- ✅ Public dashboard (no login required)
- ✅ Admin panel for editing attendance
- ✅ Bulk import/export functionality
- ✅ Attendance reports and analytics
- ✅ Facial recognition integration
- ✅ Audit logging for all admin actions
- ✅ Secure admin authentication

---

## 🚀 Quick Start

### Option 1: Windows Users (Easiest)

Simply double-click:

```
run.bat
```

This will:

1. Install dependencies automatically
2. Initialize the database
3. Create an admin user (follow prompts)
4. Start the Flask app

Then open: **http://localhost:5000**

### Option 2: Manual Setup (All Platforms)

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Initialize database and create admin user
python migrate_data.py

# 3. Run the Flask application
python app.py
```

Then open: **http://localhost:5000**

---

## 📖 Documentation

- **[SETUP_GUIDE.md](SETUP_GUIDE.md)** - Complete setup and configuration guide
- **[FEATURES.md](#features)** - Detailed feature documentation

---

## 🎯 Features

### 📅 Public Attendance Viewer

- View attendance for any date
- 6-period grid display
- Color-coded status (Present/Absent/Leave/Unknown)
- Daily summary statistics
- **No login required** - anyone can view

**URL:** `http://localhost:5000/attendance`

### 👤 Student Attendance History

- View individual student attendance records
- Filter by date range (7/14/30/60/90 days)
- Calculate attendance percentage
- **No login required**

**URL:** `http://localhost:5000/student/{UID}/attendance`

### 🔐 Admin Panel (Secured)

**Login URL:** `http://localhost:5000/admin/login`

#### Dashboard - Edit Attendance

- View attendance grid for selected date
- Edit individual attendance records
- Dropdown for each student/period: Present, Absent, Leave, Unknown
- Batch save with one click
- All changes logged with admin username and timestamp

#### Reports

- **Daily Summary:** Attendance by period with counts and percentages
- **Student Summary:** Overall attendance statistics per student
- Export to Excel

#### Bulk Import

- Upload Excel/CSV files
- Columns: UID, Date, Period1-6
- Auto-validation of student UIDs
- Preview before confirming

#### Bulk Export

- Download attendance data as Excel
- Filter by date range or specific student
- Includes all columns: Date, UID, Name, Periods 1-6, Status

---

## 📊 Project Structure

```
attendance-management/
├── app.py                       # Main Flask application
├── config.py                    # Configuration & settings
├── database.py                  # SQLAlchemy models
├── auth.py                      # Authentication & authorization
├── utils.py                     # Utility functions (period scheduling, etc.)
├── migrate_data.py              # Database initialization & migration
├── integration_helper.py        # Facial recognition integration
├── requirements.txt             # Python dependencies
├── SETUP_GUIDE.md               # Setup & configuration guide
├── README.md                    # This file
├── run.bat                      # Windows quick start script
├── run.sh                       # Linux/Mac quick start script
│
├── templates/                   # HTML templates
│   ├── base.html               # Base template with navbar & styling
│   ├── attendance_viewer.html   # Public attendance viewer
│   ├── student_attendance.html  # Student detail view
│   ├── admin_login.html         # Admin login page
│   ├── admin_dashboard.html     # Attendance editing interface
│   ├── admin_reports.html       # Reports dashboard
│   ├── admin_import.html        # Bulk import interface
│   └── error.html               # Error page
│
├── static/
│   └── style.css                # Responsive CSS styling
│
├── attendance.db                # SQLite database (created after first run)
│
├── automated_attendance.py      # Your existing recognition system (unchanged)
├── train_recognizer.py          # Training script (unchanged)
├── recognition.py              # Recognition module (unchanged)
├── face_model.yml              # Trained face model
├── label_mappings.npy          # Student label mappings
└── id_to_name.npy              # UID to name mappings
```

---

## 🔗 Integration with Facial Recognition

### Automatic Integration

Your existing `automated_attendance.py` can auto-populate the attendance database:

```python
# In automated_attendance.py

from integration_helper import auto_log_attendance, print_attendance_log

# After face recognition...
recognized_faces = detect_and_recognize_faces(frame, ...)

# Log to database
stats = auto_log_attendance(recognized_faces)
print_attendance_log(stats)
```

### Manual Integration

Use the admin panel to manually:

- Edit attendance records individually
- Bulk import from Excel/CSV
- Export for analysis

---

## ⏰ Class Schedule

**Default Schedule (Configurable):**

- **Period 1:** 09:30 - 10:30
- **Period 2:** 10:30 - 11:30
- **Period 3:** 11:30 - 12:30
- **RECESS:** 12:30 - 14:10
- **Period 4:** 14:10 - 15:10
- **Period 5:** 15:10 - 16:10
- **Period 6:** 16:10 - 17:10

**To customize:** Edit `config.py` and modify `CLASS_SCHEDULE` dictionary.

---

## 🗄️ Database Schema

### Students

```
id, uid (unique), name, email, status, created_at, updated_at
```

### Attendance

```
id, student_id, date, period (1-6), status, confidence,
recorded_by, notes, created_at, updated_at
```

### AdminUsers

```
id, username (unique), email, password_hash, is_active, role, created_at, updated_at
```

### AdminLogs (Audit Trail)

```
id, admin_id, action, entity_type, entity_id, old_value, new_value, details, created_at
```

---

## 🔐 Security Features

- ✅ **Password Hashing:** All passwords hashed using Werkzeug
- ✅ **Session Management:** Automatic logout after 2 hours of inactivity
- ✅ **Audit Logging:** All admin actions logged with username & timestamp
- ✅ **Input Validation:** All user inputs validated before database operations
- ✅ **SQL Injection Prevention:** SQLAlchemy ORM prevents SQL injection
- ✅ **Admin Authentication:** Secure login required for sensitive operations

---

## 📝 Usage Examples

### View Today's Attendance

```
http://localhost:5000/attendance?date=2024-01-15
```

### View Specific Student

```
http://localhost:5000/student/TNU2023053100002/attendance?days=30
```

### Import Attendance Data

1. Navigate to **Admin Panel → Bulk Import**
2. Upload Excel file with columns: UID, Date, Period1-6
3. Review preview
4. Confirm import

### Export Attendance

1. Navigate to **Admin Panel → Reports**
2. Select report type and date range
3. Click **Export as Excel**

---

## 🛠️ Configuration

### Change Admin Session Timeout

Edit `config.py`:

```python
PERMANENT_SESSION_LIFETIME = timedelta(hours=4)  # 4 hours
```

### Change Database Location

Edit `config.py`:

```python
SQLALCHEMY_DATABASE_URI = 'sqlite:///path/to/custom/location/attendance.db'
```

### Add Custom Attendance Status

Edit `config.py`:

```python
ATTENDANCE_STATUS = {
    'present': 'Present',
    'absent': 'Absent',
    'leave': 'Leave',
    'unknown': 'Unknown',
    'half_day': 'Half Day'  # New status
}
```

---

## ❓ Troubleshooting

| Issue                    | Solution                                                       |
| ------------------------ | -------------------------------------------------------------- |
| Port 5000 already in use | Edit `app.py` and change port to 5001                          |
| Students not showing     | Run `python migrate_data.py` to import from recognition system |
| Admin login fails        | Delete database and re-run `python migrate_data.py`            |
| Database locked error    | Close any other Flask instances running                        |
| Import fails             | Ensure Excel columns are named: UID, Date, Period1-6           |

---

## 📊 Sample Workflow

1. **Setup** (One-time)
   - Run `python migrate_data.py`
   - Create admin user
   - Start Flask app

2. **Daily Usage**
   - Run facial recognition: `python automated_attendance.py start`
   - Attendance auto-populates database
   - View dashboard: http://localhost:5000/attendance
   - Admin can edit as needed via admin panel

3. **Reporting**
   - Generate daily/student reports
   - Export to Excel for analysis
   - Share attendance data

---

## 📈 Scalability

- **SQLite:** Suitable for ~1000 students, 1 year of data
- **For larger deployments:** Migrate to PostgreSQL or MySQL
- **Performance:** Indexed queries on date and period for fast lookups

---

## 📞 Support

For issues or questions:

1. **Check SETUP_GUIDE.md** - Comprehensive setup documentation
2. **Review config.py** - All configuration options
3. **Check Flask console** - Error messages and logs
4. **Verify database** - Use SQLite browser to inspect `attendance.db`

---

## 📄 License

This project is provided for educational and institutional use.

---

## 🎉 Getting Started

**1. Install dependencies:**

```bash
pip install -r requirements.txt
```

**2. Initialize database:**

```bash
python migrate_data.py
```

**3. Run application:**

```bash
python app.py
```

**4. Open browser:**

```
http://localhost:5000
```

---

**Built with:** Flask, SQLAlchemy, SQLite, OpenCV  
**Python:** 3.8+  
**License:** MIT

🚀 **Happy Attendance Tracking!**
