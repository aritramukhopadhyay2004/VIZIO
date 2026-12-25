# TODO - Classroom Attendance System

## Completed Files

- [x] recognition.py - Fixed face detection (now uses webcam if image not found)
- [x] train_recognizer.py - Face model trainer
- [x] automated_attendance.py - Main attendance system (fixed label_names bug)
- [x] README.md - Complete documentation
- [x] haarcascade_frontalface_default.xml - Copied to project folder
- [x] test_recognition.py - Real-time face recognition test

## ✅ All Tested & Working

### Test Results:

1. **Face Detection**: Working via webcam
2. **Face Training**: 64 face samples from 4 students trained successfully
3. **Real-time Recognition**: All 4 students recognized by name and UID

### Trained Students:

- Arpan Pramanik (UID: TNU2023053100002) - 13 samples
- Hiranmoy Das (UID: TNU2023053100024) - 11 samples
- Shankha Shubhra Maiti (UID: TNU2023053100028) - 15 samples
- Aritra Mukhopadhyay (UID: TNU2023053100029) - 25 samples

## Bugs Fixed

1. **recognition.py**: Now uses webcam if test image not found (previously required fb2-team.jpeg)
2. **automated_attendance.py**: Fixed label_names not passed to detect_and_recognize_faces function

## How to Run

### Run Attendance System

```bash
python automated_attendance.py start  # First scan (class start)
python automated_attendance.py end    # Second scan (15 min before end)
```
