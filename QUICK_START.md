# 🚀 QUICK START REFERENCE

## Installation (Windows)

**Option 1: Automatic**

```bash
run.bat
```

**Option 2: Manual**

```bash
pip install -r requirements.txt
python migrate_data.py
python app.py
```

## Installation (Linux/Mac)

```bash
bash run.sh
```

## Access Dashboard

**Open in browser:**

```
http://localhost:5000
```

---

## 📊 URLs Cheat Sheet

| Feature         | URL                         | Login Required |
| --------------- | --------------------------- | -------------- |
| View Attendance | `/attendance`               | ❌ No          |
| Student History | `/student/{UID}/attendance` | ❌ No          |
| Admin Login     | `/admin/login`              | ❌ No          |
| Admin Dashboard | `/admin/dashboard`          | ✅ Yes         |
| Reports         | `/admin/reports`            | ✅ Yes         |
| Bulk Import     | `/admin/import`             | ✅ Yes         |
| Bulk Export     | `/admin/export`             | ✅ Yes         |
| Logout          | `/admin/logout`             | ✅ Yes         |

---

## 🎓 Your 4 Trained Students

These students are already in the system:

1. **Arpan Pramanik**
   - UID: `TNU2023053100002`

2. **Hiranmoy Das**
   - UID: `TNU2023053100024`

3. **Shankha Shubhra Maiti**
   - UID: `TNU2023053100028`

4. **Aritra Mukhopadhyay**
   - UID: `TNU2023053100029`

---

## 📁 Project Files

### Key Files

- `app.py` - Main application
- `database.py` - Database models
- `config.py` - Settings & class schedule
- `migrate_data.py` - Setup script
- `integration_helper.py` - Recognition integration

### Templates (8 files)

- `templates/base.html` - Base layout
- `templates/attendance_viewer.html` - Public view
- `templates/admin_dashboard.html` - Edit interface
- And 5 more...

### Static Files

- `static/style.css` - Responsive design

---

## ⏰ Class Schedule

| Period        | Time              | Duration   |
| ------------- | ----------------- | ---------- |
| Period 1      | 09:30 - 10:30     | 1 hour     |
| Period 2      | 10:30 - 11:30     | 1 hour     |
| Period 3      | 11:30 - 12:30     | 1 hour     |
| 🔴 **RECESS** | **12:30 - 14:10** | **40 min** |
| Period 4      | 14:10 - 15:10     | 1 hour     |
| Period 5      | 15:10 - 16:10     | 1 hour     |
| Period 6      | 16:10 - 17:10     | 1 hour     |

---

## 🔧 Configuration

**Edit in `config.py`:**

- Class schedule times
- Recess timing
- Session timeout (default: 2 hours)
- Attendance statuses
- Database location

---

## 📦 Dependencies Installed

```
Flask==3.0.0
Flask-SQLAlchemy==3.1.1
SQLAlchemy==2.0.23
Werkzeug==3.0.1
openpyxl==3.1.2
pandas==2.1.4
numpy==1.26.2
opencv-python==4.8.1.78
python-dotenv==1.0.0
```

---

## 💾 Database

**File:** `attendance.db` (created after first run)

**Tables:**

1. `students` - Student records
2. `attendance` - Daily attendance
3. `admin_users` - Admin accounts
4. `admin_logs` - Audit trail

---

## 🔒 Admin Credentials

Created during `migrate_data.py` setup

**Format:** username + password (you choose)

---

## 📤 Bulk Import Format

**Excel columns required:**

```
UID | Date | Period1 | Period2 | Period3 | Period4 | Period5 | Period6
TNU2023053100002 | 2024-01-15 | present | present | absent | leave | present | present
```

**Valid values:** `present`, `absent`, `leave`, `unknown`

---

## 📥 Bulk Export

Gets all or filtered attendance:

- Filter by date range
- Filter by student UID
- Download as `.xlsx` file

---

## 🔗 Facial Recognition Integration

**Add to your `automated_attendance.py`:**

```python
from integration_helper import auto_log_attendance

# After face recognition
recognized_faces = detect_and_recognize_faces(...)
stats = auto_log_attendance(recognized_faces)
```

**Auto features:**

- ✅ Detects current period from time
- ✅ Finds student by UID
- ✅ Creates/updates record
- ✅ Records confidence score
- ✅ Logs as 'system' recorded

---

## 🆘 Quick Fixes

**Port 5000 in use:**

- Edit `app.py` line 159
- Change `port=5000` to `port=5001`

**Students not appearing:**

```bash
python migrate_data.py
```

**Admin login fails:**

```bash
# Delete database and restart
del attendance.db
python migrate_data.py
```

**Import fails:**

- Check Excel columns: UID, Date, Period1-6
- Check date format: YYYY-MM-DD

---

## 📋 Features Included

✅ Public attendance viewer  
✅ Student history view  
✅ Admin login (secure)  
✅ Edit attendance  
✅ Bulk import/export  
✅ Daily reports  
✅ Student reports  
✅ Audit logging  
✅ Responsive design  
✅ Facial recognition ready

---

## 🎯 Typical Day

1. **Morning:** Run facial recognition → attendance auto-populates
2. **Anytime:** Open dashboard → view attendance by date
3. **Admin:** Correct/edit records as needed
4. **End of day:** Export report if needed

---

## 📞 Need Help?

**Check these files:**

- `SETUP_GUIDE.md` - Complete setup guide
- `README_DASHBOARD.md` - Feature documentation
- `IMPLEMENTATION_COMPLETE.md` - What was built
- Code comments in `app.py` and other files

---

**Happy Attendance Tracking!** 🎉
