from database import AdminUser
from app import app

with app.app_context():
    users = AdminUser.query.all()
    print(f"Total admin users: {len(users)}")
    for user in users:
        print(f"  - Username: {user.username}, Email: {user.email}, Active: {user.is_active}")
    
    if len(users) == 0:
        print("\n⚠️ NO ADMIN USER FOUND!")
        print("Run: python migrate_data.py")
