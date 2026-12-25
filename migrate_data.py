"""
Migration script to import students from existing face recognition label mappings
into the SQLite database.

Usage:
    python migrate_data.py [--auto]
"""

import os
import sys
import numpy as np
from datetime import datetime
from app import app, db
from database import Student, AdminUser


def migrate_students_from_labels():
    """
    Load students from label_mappings.npy and id_to_name.npy
    and populate the SQLite students table
    """
    try:
        # Check if label mapping files exist
        if not os.path.exists('label_mappings.npy'):
            print("Note: label_mappings.npy not found, skipping student label import.")
            return True
        
        if not os.path.exists('id_to_name.npy'):
            print("Note: id_to_name.npy not found, skipping student label import.")
            return True
        
        print("\n" + "="*60)
        print("MIGRATION: Import Students from Recognition System")
        print("="*60 + "\n")
        
        # Load label mappings
        print("Loading label mappings...")
        label_mappings = np.load('label_mappings.npy', allow_pickle=True).item()
        id_to_name = np.load('id_to_name.npy', allow_pickle=True).item()
        
        print(f"Found {len(label_mappings)} students in label mappings")
        print(f"Found {len(id_to_name)} students in name mappings\n")
        
        # Start migration within app context
        with app.app_context():
            imported_count = 0
            updated_count = 0
            error_count = 0
            
            for label_id, uid in label_mappings.items():
                try:
                    name = id_to_name.get(uid, "Unknown")
                    
                    # Check if student already exists
                    existing_student = Student.query.filter_by(uid=uid).first()
                    
                    if existing_student:
                        # Update if name changed
                        if existing_student.name != name:
                            existing_student.name = name
                            db.session.add(existing_student)
                            updated_count += 1
                            print(f"[OK] Updated: {uid} - {name}")
                    else:
                        # Create new student
                        student = Student(
                            uid=uid,
                            name=name,
                            status='active'
                        )
                        db.session.add(student)
                        imported_count += 1
                        print(f"[OK] Imported: {uid} - {name}")
                
                except Exception as e:
                    error_count += 1
                    print(f"[X] Error importing {uid}: {str(e)}")
            
            # Commit all changes
            try:
                db.session.commit()
                print(f"\n" + "="*60)
                print("Migration Summary")
                print("="*60)
                print(f"Imported:  {imported_count} new students")
                print(f"Updated:   {updated_count} students")
                print(f"Errors:    {error_count}")
                print(f"Total:     {imported_count + updated_count} students in database")
                print("="*60 + "\n")
                
                return True
            
            except Exception as e:
                db.session.rollback()
                print(f"\n[X] Error committing changes: {str(e)}")
                return False
    
    except Exception as e:
        print(f"\n[X] Migration failed: {str(e)}")
        return False


def create_default_admin(auto: bool = False):
    """
    Create a default admin user for initial setup
    """
    from auth import create_admin_user
    
    print("\n" + "="*60)
    print("CREATE DEFAULT ADMIN USER")
    print("="*60 + "\n")
    
    with app.app_context():
        # Check if admin already exists
        existing_admin = AdminUser.query.filter_by(role='admin').first()
        if existing_admin:
            print(f"[OK] Existing admin account found: '{existing_admin.username}'")
            return True

        if auto or not sys.stdin.isatty():
            username = os.getenv("ADMIN_USER", "admin")
            password = os.getenv("ADMIN_PASS", "admin123")
            print(f"Non-interactive session detected. Auto-creating admin user: '{username}'")
        else:
            username = input("Enter admin username (default: admin): ").strip() or "admin"
            password = input("Enter admin password (default: admin123): ").strip() or "admin123"
        
        admin, message = create_admin_user(username, password)
        print(f"\n{message}")
        return admin is not None


def main():
    """Main migration function"""
    auto = "--auto" in sys.argv or "-y" in sys.argv
    print("\n" + "="*60)
    print("ATTENDANCE MANAGEMENT SYSTEM - DATA MIGRATION")
    print("="*60 + "\n")
    
    # Step 1: Ensure database is initialized
    print("Step 1: Initializing database...")
    try:
        with app.app_context():
            db.create_all()
        print("[OK] Database initialized\n")
    except Exception as e:
        print(f"[X] Error initializing database: {str(e)}")
        return False
    
    # Step 2: Migrate students
    print("Step 2: Importing students from recognition system...")
    if not migrate_students_from_labels():
        print("Migration failed!")
        return False
    
    # Step 3: Create admin user
    print("Step 3: Creating admin user...")
    if not create_default_admin(auto=auto):
        print("Failed to create admin user")
        return False
    
    print("\n" + "="*60)
    print("[OK] MIGRATION COMPLETED SUCCESSFULLY!")
    print("="*60)
    print("\nYou can now:")
    print("  1. Run the Flask app:  python app.py")
    print("  2. Open http://localhost:5000 in your browser")
    print("  3. Use admin credentials to access the admin panel")
    print("\n")
    
    return True


if __name__ == '__main__':
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\nMigration cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\nFatal error: {str(e)}")
        sys.exit(1)
