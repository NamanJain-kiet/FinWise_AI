"""
Setup script for FinWise_AI - Creates initial database and default categories
"""

from app import app
from database import db_session, engine
from models import Base, User, Category
from db_utils import db_safe_session
from werkzeug.security import generate_password_hash
from models import AccountType

def setup_database():
    """Initialize database and create default categories for admin user"""
    print("Creating database tables...")
    Base.metadata.create_all(engine)
    print("✓ Database tables created")

    with db_safe_session():
        # Check if admin user exists
        admin = db_session.query(User).filter_by(email='admin@spft.com').first()
        if not admin:
            print("Creating admin user...")
            admin = User(
                email='admin@spft.com',
                password_hash=generate_password_hash('admin123'),  # Change this!
                full_name='System Administrator',
                account_type=AccountType.PARENT,
                role='admin',
                is_active=True,
            )
            db_session.add(admin)
            db_session.commit()
            print("✓ Admin user created (email: admin@spft.com, password: admin123)")
            print("⚠️  WARNING: Change the admin password immediately!")
        else:
            if admin.role != 'admin':
                admin.role = 'admin'
                db_session.add(admin)
                db_session.commit()
            print("✓ Admin user already exists")
    
    print("\nSetup complete!")
    print("\nNext steps:")
    print("1. Run: python app.py")
    print("2. Visit: http://localhost:5000")
    print("3. Register a new account or login as admin")

if __name__ == '__main__':
    with app.app_context():
        setup_database()



