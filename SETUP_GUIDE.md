# Attendance Management Dashboard - Setup & Running Guide

## Overview

This is a web-based attendance management dashboard built with Flask and SQLite. It integrates with your existing facial recognition system to display, track, and manage attendance for 6 periods per day.

---

## Project Structure

```
attendance-management/
├── app.py                    # Main Flask application
├── config.py                 # Configuration settings
├── database.py              # SQLAlchemy models & database initialization
├── auth.py                  # Authentication & authorization
├── utils.py                 # Utility functions
├── migrate_data.py          # Data migration script
├── requirements.txt         # Python dependencies
├── attendance.db            # SQLite database (created after first run)
├── templates/               # HTML templates
│   ├── base.html           # Base template
│   ├── attendance_viewer.html     # Public attendance viewer
│   ├── student_attendance.html    # Student detail view
│   ├── admin_login.html          # Admin login page
│   ├── admin_dashboard.html      # Admin editing panel
│   ├── admin_reports.html        # Reports page
│   ├── admin_import.html         # Bulk import page
│   └── error.html                # Error page
├── static/
│   └── style.css            # Stylesheet
├── automated_attendance.py   # Existing recognition system (unchanged)
├── face_model.yml           # Trained face model
├── label_mappings.npy       # Label mappings
└── id_to_name.npy           # ID to name mappings
```

---

## Setup Instructions

### Step 1: Install Python Dependencies

```bash
pip install -r requirements.txt
```

This will install:

- Flask (web framework)
- Flask-SQLAlchemy (database ORM)
- SQLAlchemy (database toolkit)
- Werkzeug (security utilities)
- openpyxl & pandas (Excel support)
- opencv-python (optional, for face recognition)

### Step 2: Initialize Database & Create Admin User

Run the migration script to:

- Create SQLite database
- Import students from your existing recognition system
- Create an admin user account

```bash
python migrate_data.py
```

**Follow the prompts:**

1. Enter admin username (default: `admin`)
2. Enter admin password (will be hashed)
3. Confirm password

**Example:**

```
Enter admin username (default: admin): [admin]
Enter admin password: [your-password]
Confirm password: [your-password]
```

### Step 3: Run the Flask Application

```bash
python app.py
```

You should see output like:

```
 * Serving Flask app 'app'
 * Debug mode: on
 * Running on http://127.0.0.1:5000
```

### Step 4: Access the Dashboard

Open your browser and go to:

```
http://localhost:5000
```

---

## Features & Usage

### 📅 Public Attendance Viewer (No Login Required)

**URL:** `http://localhost:5000/attendance`

- View daily attendance by date
- 6-period grid showing student attendance status
- Color-coded status indicators:
  - 🟢 **Green (✓)** = Present
  - 🔴 **Red (✗)** = Absent
  - 🟡 **Yellow (L)** = Leave
  - ⚫ **Gray (?)** = Unknown/Not recorded
- Daily summary showing total present/absent/leave/unknown counts
- Navigate to previous/future dates

### 👤 Student Attendance History (No Login Required)

**URL:** `http://localhost:5000/student/{UID}/attendance`

- View specific student's attendance history
- Filter by date range (7, 14, 30, 60, 90 days)
- Display attendance percentage
- Show trend over time

Example: `http://localhost:5000/student/TNU2023053100002/attendance`

### 🔐 Admin Panel (Login Required)

#### Login

**URL:** `http://localhost:5000/admin/login`

- Username: (as created during setup)
- Password: (as created during setup)

#### Edit Attendance

**URL:** `http://localhost:5000/admin/dashboard`

- Select a date to view/edit attendance
- Edit attendance for each student per period
- Dropdown options: Present, Absent, Leave, Unknown
- Save button to commit changes
- All changes are logged for audit trail
- Admin name and timestamp recorded

**How to Edit:**

1. Select a date
2. Click on any attendance cell (dropdown appears)
3. Select new status
4. Click "Save Changes"
5. Confirm the save operation

#### View Reports

**URL:** `http://localhost:5000/admin/reports`

**Two report types:**

1. **Daily Summary Report**
   - Shows attendance summary per period
   - Total students present/absent/leave per period
   - Attendance rate for each period

2. **Student Summary Report**
   - Attendance statistics for each student
   - Total classes, present count, absence count
   - Overall attendance percentage
   - Color-coded by attendance threshold (75%+ = green)

#### Bulk Import

**URL:** `http://localhost:5000/admin/import`

**File Format:**

- Excel (.xlsx, .xls) or CSV (.csv)
- Required columns: `UID`, `Date`
- Optional columns: `Period1`, `Period2`, ..., `Period6`
- Date format: YYYY-MM-DD
- Status values: present, absent, leave, unknown

**Example Excel Structure:**

```
UID                  | Date       | Period1 | Period2 | Period3 | Period4 | Period5 | Period6
TNU2023053100002     | 2024-01-15 | present | present | absent  | leave   | present | present
TNU2023053100024     | 2024-01-15 | present | absent  | present | present | present | absent
```

#### Bulk Export

**URL:** `http://localhost:5000/admin/export`

- Download attendance data as Excel file
- Filter by date range
- Filter by specific student or all students
- Columns: Date, UID, Name, Period1-6, Status

---

## Class Schedule Configuration

The default class schedule is configured in `config.py`:

```python
CLASS_SCHEDULE = {
    1: {"start": "09:30", "end": "10:30", "name": "Period 1"},
    2: {"start": "10:30", "end": "11:30", "name": "Period 2"},
    3: {"start": "11:30", "end": "12:30", "name": "Period 3"},
    # RECESS: 12:30 - 14:10
    4: {"start": "14:10", "end": "15:10", "name": "Period 4"},
    5: {"start": "15:10", "end": "16:10", "name": "Period 5"},
    6: {"start": "16:10", "end": "17:10", "name": "Period 6"},
}

RECESS_START = "12:30"
RECESS_END = "14:10"
```

**To modify:**

1. Edit `config.py`
2. Update the times in 24-hour format (HH:MM)
3. Restart Flask application

---

## Integration with Facial Recognition System

To automatically populate attendance from your facial recognition system:

1. Modify `automated_attendance.py` to use the Flask database instead of (or in addition to) Excel
2. Add database insertion code after face recognition

**Example modification to `automated_attendance.py`:**

```python
from database import db, Student, Attendance
from utils import get_closest_period
from datetime import datetime, date

# After recognizing faces...
for name, uid, confidence in recognized_faces:
    student = Student.query.filter_by(uid=uid).first()
    if student:
        current_period = get_closest_period(datetime.now())
        if current_period:
            record = Attendance.query.filter_by(
                student_id=student.id,
                date=date.today(),
                period=current_period
            ).first()

            if not record:
                record = Attendance(
                    student_id=student.id,
                    date=date.today(),
                    period=current_period,
                    status='present',
                    confidence=confidence,
                    recorded_by='system'
                )
                db.session.add(record)
            else:
                record.status = 'present'

            db.session.commit()
```

---

## Database Schema

### Students Table

```sql
id (PK), uid (unique), name, email, status, created_at, updated_at
```

### Attendance Table

```sql
id (PK), student_id (FK), date, period (1-6), status,
confidence, recorded_by, notes, created_at, updated_at
```

### AdminUsers Table

```sql
id (PK), username (unique), email, password_hash, is_active,
role, created_at, updated_at
```

### AdminLogs Table (Audit Trail)

```sql
id (PK), admin_id (FK), action, entity_type, entity_id,
old_value, new_value, details, created_at
```

---

## Troubleshooting

### Issue: "Module not found" errors

**Solution:**

```bash
pip install -r requirements.txt
```

### Issue: "Database locked" or SQLite errors

**Solution:**

- Ensure only one Flask instance is running
- Delete `attendance.db` and run migration again
- Check file permissions on the database file

### Issue: Admin login not working

**Solution:**

1. Check username and password spelling
2. Re-run `python migrate_data.py` to create new admin
3. Check if admin user exists in database

### Issue: Students not showing in list

**Solution:**

1. Ensure `label_mappings.npy` and `id_to_name.npy` exist in project folder
2. Run `python migrate_data.py` to import students
3. Check database: `python -c "from database import db, Student; print(Student.query.all())"`

### Issue: Port 5000 already in use

**Solution:**
Change the port in `app.py`:

```python
if __name__ == '__main__':
    app.run(debug=True, port=5001)  # Use port 5001 instead
```

---

## Advanced Configuration

### Change Database Location

Edit `config.py`:

```python
SQLALCHEMY_DATABASE_URI = 'sqlite:///path/to/attendance.db'
```

### Change Session Timeout

Edit `config.py`:

```python
PERMANENT_SESSION_LIFETIME = timedelta(hours=2)  # 2 hours
```

### Change Attendance Status Options

Edit `config.py`:

```python
ATTENDANCE_STATUS = {
    'present': 'Present',
    'absent': 'Absent',
    'leave': 'Leave',
    'unknown': 'Unknown',
    'half_day': 'Half Day'  # Add custom status
}
```

### Enable/Disable Features

In `config.py`, you can enable/disable:

- Email notifications (currently disabled)
- Debug mode (for development)
- Database modification tracking

---

## Security Best Practices

1. **Change Default Credentials:** Always create new admin user with strong password
2. **Use HTTPS in Production:** Deploy with SSL/TLS certificate
3. **Database Backups:** Regularly backup `attendance.db`
4. **Admin Access Logs:** Review admin logs for unauthorized access attempts
5. **Password Hashing:** All passwords are hashed using Werkzeug
6. **Session Management:** Sessions expire after configured time (default 2 hours)

---

## Performance Tips

- Database is SQLite (suitable for ~1000 students, 1 year data)
- For larger deployments, migrate to PostgreSQL
- Indexes on date and period for fast queries
- Attendance grid displays with pagination if needed

---

## Support & Troubleshooting

For issues:

1. Check Flask console output for error messages
2. Review `admin_logs` table for user actions
3. Verify data in `attendance.db` using SQLite browser
4. Check `config.py` settings match your requirements

---

## Next Steps

1. ✅ Database initialized
2. ✅ Admin user created
3. ✅ Flask app running
4. 📊 Start using the dashboard
5. 🔗 Integrate facial recognition system
6. 📈 Monitor attendance trends
7. 📤 Generate reports and export data

---

**Dashboard is ready to use!** 🎉

Visit: http://localhost:5000
