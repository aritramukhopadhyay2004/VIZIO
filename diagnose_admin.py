"""Test admin login functionality"""
from app import app
from database import AdminUser
from auth import verify_admin_credentials
from werkzeug.security import check_password_hash

print("=" * 60)
print("ADMIN PANEL DIAGNOSTIC TEST")
print("=" * 60)

with app.app_context():
    print("\n1. Checking admin users in database...")
    users = AdminUser.query.all()
    print(f"   Total admin users: {len(users)}")
    
    for user in users:
        print(f"\n   Username: '{user.username}'")
        print(f"   Email: {user.email}")
        print(f"   Active: {user.is_active}")
        print(f"   Role: {user.role}")
        print(f"   Password hash stored: {bool(user.password_hash)}")
        print(f"   Hash length: {len(user.password_hash)}")
    
    if len(users) == 0:
        print("\n   ❌ ERROR: NO ADMIN USER EXISTS!")
        print("   Run: python migrate_data.py")
    else:
        print("\n2. Testing password verification...")
        admin = users[0]
        test_passwords = [
            'password123',
            'admin',
            'MY ADMIN',
            'test'
        ]
        
        for pwd in test_passwords:
            result = admin.check_password(pwd)
            print(f"   Password '{pwd}': {result}")
        
        print("\n3. Testing verify_admin_credentials function...")
        result = verify_admin_credentials(admin.username, 'password123')
        if result:
            print(f"   ✓ Credentials work for 'password123'")
        else:
            print(f"   ✗ Credentials failed for 'password123'")
            print(f"   ℹ️ You need to use the password YOU set during setup")
        
        print("\n4. Session configuration...")
        print(f"   Secret key: {'*' * 10 if app.config.get('SECRET_KEY') else 'NOT SET'}")
        print(f"   Session timeout: {app.config.get('PERMANENT_SESSION_LIFETIME')}")
        print(f"   Database: {app.config.get('SQLALCHEMY_DATABASE_URI')}")

print("\n" + "=" * 60)
print("DIAGNOSIS COMPLETE")
print("=" * 60)
