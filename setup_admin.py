"""Quick setup script to create admin user and initialize database"""
import os
from app import app
from database import db, init_db, AdminUser, Student

print("=" * 60)
print("ATTENDANCE SYSTEM - QUICK SETUP")
print("=" * 60)

# Remove old database if it exists
if os.path.exists('attendance.db'):
    print("\n⚠️ Removing old database...")
    os.remove('attendance.db')

# Initialize database
print("\n📦 Initializing database...")
with app.app_context():
    # Database already initialized in app import
    db.create_all()
    
    # Import students from labels
    print("\n📚 Importing students from recognition system...")
    from migrate_data import migrate_students_from_labels
    migrate_students_from_labels()
    
    # Create admin user
    print("\n🔐 Creating admin user...")
    username = "admin"
    password = "password123"
    
    # Check if user already exists
    existing = AdminUser.query.filter_by(username=username).first()
    if existing:
        db.session.delete(existing)
        db.session.commit()
    
    admin = AdminUser(username=username)
    admin.set_password(password)
    admin.is_active = True
    admin.role = 'admin'
    
    db.session.add(admin)
    db.session.commit()
    
    print(f"\n✓ Admin account created!")
    print(f"  Username: {username}")
    print(f"  Password: {password}")
    
    # List all students
    students = Student.query.all()
    print(f"\n✓ {len(students)} students imported:")
    for student in students:
        print(f"  - {student.name} ({student.uid})")

print("\n" + "=" * 60)
print("SETUP COMPLETE - READY TO RUN!")
print("=" * 60)
print("\nNext step: python app.py")
