from functools import wraps
from flask import session, redirect, url_for, request
from database import db, AdminUser


def login_required(f):
    """Decorator to require admin login"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'admin_id' not in session:
            return redirect(url_for('admin_login', next=request.url))
        return f(*args, **kwargs)
    return decorated_function


def get_current_admin():
    """Get current logged-in admin user"""
    admin_id = session.get('admin_id')
    if admin_id:
        return AdminUser.query.get(admin_id)
    return None


def create_admin_user(username, password, email=None, role='admin'):
    """Create a new admin user"""
    if AdminUser.query.filter_by(username=username).first():
        return None, "Username already exists"
    
    admin = AdminUser(username=username, email=email, role=role)
    admin.set_password(password)
    
    db.session.add(admin)
    try:
        db.session.commit()
        return admin, "Admin user created successfully"
    except Exception as e:
        db.session.rollback()
        return None, f"Error creating admin user: {str(e)}"


def verify_admin_credentials(username, password):
    """Verify admin credentials and return admin user if valid"""
    admin = AdminUser.query.filter_by(username=username).first()
    
    if admin and admin.check_password(password) and admin.is_active:
        return admin
    return None


def log_admin_action(admin_id, action, entity_type=None, entity_id=None, 
                     old_value=None, new_value=None, details=None):
    """Log an admin action for audit trail"""
    from database import AdminLog
    
    log_entry = AdminLog(
        admin_id=admin_id,
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        old_value=str(old_value) if old_value else None,
        new_value=str(new_value) if new_value else None,
        details=details
    )
    
    db.session.add(log_entry)
    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        print(f"Error logging admin action: {str(e)}")
