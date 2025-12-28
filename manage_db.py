#!/usr/bin/env python3
"""
Database Management Script for Purchase Order Tracking System
Provides utilities for database operations, user management, and data seeding
"""

import os
import sys
import argparse
from datetime import datetime, timedelta
import getpass

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

try:
    from sqlalchemy import create_engine, text
    from sqlalchemy.orm import sessionmaker
    from database import Base, get_db
    import models
    import auth
    from decouple import config
except ImportError as e:
    print(f"❌ Error importing modules: {e}")
    print("Make sure you're in the project root directory and backend dependencies are installed.")
    sys.exit(1)

# Database configuration
DATABASE_URL = config("DATABASE_URL", default="sqlite:///./backend/po_tracking.db")
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def create_tables():
    """Create all database tables"""
    try:
        Base.metadata.create_all(bind=engine)
        print("✅ Database tables created successfully")
        return True
    except Exception as e:
        print(f"❌ Error creating tables: {e}")
        return False

def drop_tables():
    """Drop all database tables"""
    try:
        Base.metadata.drop_all(bind=engine)
        print("✅ Database tables dropped successfully")
        return True
    except Exception as e:
        print(f"❌ Error dropping tables: {e}")
        return False

def reset_database():
    """Reset database (drop and recreate all tables)"""
    print("⚠️  This will delete ALL data in the database!")
    confirm = input("Type 'YES' to confirm: ")
    if confirm != 'YES':
        print("❌ Database reset cancelled")
        return False
    
    if drop_tables() and create_tables():
        print("✅ Database reset completed")
        return True
    return False

def create_admin_user():
    """Create default admin user"""
    db = SessionLocal()
    try:
        # Check if admin already exists
        existing_admin = db.query(models.User).filter(models.User.username == "admin").first()
        if existing_admin:
            print("⚠️  Admin user already exists")
            return False
        
        admin_user = models.User(
            email="admin@company.com",
            username="admin",
            full_name="System Administrator",
            hashed_password=auth.get_password_hash("admin123"),
            role=models.UserRole.IT_ADMIN,
            is_active=True
        )
        db.add(admin_user)
        db.commit()
        print("✅ Default admin user created (admin/admin123)")
        return True
    except Exception as e:
        print(f"❌ Error creating admin user: {e}")
        db.rollback()
        return False
    finally:
        db.close()

def create_user():
    """Interactive user creation"""
    print("\n👤 Create New User")
    print("-" * 30)
    
    # Get user input
    email = input("Email: ").strip()
    username = input("Username: ").strip()
    full_name = input("Full Name: ").strip()
    
    print("\nAvailable roles:")
    for i, role in enumerate(models.UserRole, 1):
        print(f"  {i}. {role.value}")
    
    while True:
        try:
            role_choice = int(input("Select role (1-4): "))
            if 1 <= role_choice <= 4:
                role = list(models.UserRole)[role_choice - 1]
                break
            else:
                print("Invalid choice. Please select 1-4.")
        except ValueError:
            print("Please enter a number.")
    
    password = getpass.getpass("Password: ")
    confirm_password = getpass.getpass("Confirm Password: ")
    
    if password != confirm_password:
        print("❌ Passwords don't match")
        return False
    
    # Create user
    db = SessionLocal()
    try:
        # Check if user already exists
        existing_user = db.query(models.User).filter(
            (models.User.email == email) | (models.User.username == username)
        ).first()
        
        if existing_user:
            print("❌ User with this email or username already exists")
            return False
        
        new_user = models.User(
            email=email,
            username=username,
            full_name=full_name,
            hashed_password=auth.get_password_hash(password),
            role=role,
            is_active=True
        )
        db.add(new_user)
        db.commit()
        print(f"✅ User '{username}' created successfully with role '{role.value}'")
        return True
    except Exception as e:
        print(f"❌ Error creating user: {e}")
        db.rollback()
        return False
    finally:
        db.close()

def list_users():
    """List all users"""
    db = SessionLocal()
    try:
        users = db.query(models.User).all()
        if not users:
            print("No users found")
            return
        
        print("\n👥 Users List")
        print("-" * 80)
        print(f"{'ID':<4} {'Username':<15} {'Email':<25} {'Role':<15} {'Active':<8} {'Created'}")
        print("-" * 80)
        
        for user in users:
            created = user.created_at.strftime("%Y-%m-%d") if user.created_at else "N/A"
            active = "Yes" if user.is_active else "No"
            print(f"{user.id:<4} {user.username:<15} {user.email:<25} {user.role.value:<15} {active:<8} {created}")
        
    except Exception as e:
        print(f"❌ Error listing users: {e}")
    finally:
        db.close()

def seed_sample_data():
    """Create sample data for testing"""
    db = SessionLocal()
    try:
        # Create sample users if they don't exist
        sample_users = [
            {
                "email": "po.generator@company.com",
                "username": "po_gen",
                "full_name": "PO Generator User",
                "role": models.UserRole.PO_GENERATOR,
                "password": "password123"
            },
            {
                "email": "factory@company.com",
                "username": "factory",
                "full_name": "Factory Entry User",
                "role": models.UserRole.FACTORY_ENTRY,
                "password": "password123"
            },
            {
                "email": "accounts@company.com",
                "username": "accounts",
                "full_name": "Accounts Admin User",
                "role": models.UserRole.ACCOUNTS_ADMIN,
                "password": "password123"
            }
        ]
        
        created_users = []
        for user_data in sample_users:
            existing = db.query(models.User).filter(models.User.username == user_data["username"]).first()
            if not existing:
                user = models.User(
                    email=user_data["email"],
                    username=user_data["username"],
                    full_name=user_data["full_name"],
                    hashed_password=auth.get_password_hash(user_data["password"]),
                    role=user_data["role"],
                    is_active=True
                )
                db.add(user)
                created_users.append(user_data["username"])
        
        # Create sample PO
        admin_user = db.query(models.User).filter(models.User.username == "admin").first()
        if admin_user:
            existing_po = db.query(models.PurchaseOrder).filter(models.PurchaseOrder.po_number == "SAMPLE-001").first()
            if not existing_po:
                sample_po = models.PurchaseOrder(
                    po_number="SAMPLE-001",
                    vendor_name="ABC Suppliers Ltd",
                    po_date=datetime.now(),
                    total_amount=2500.00,
                    created_by=admin_user.id,
                    status=models.POStatus.PENDING
                )
                db.add(sample_po)
                db.commit()
                db.refresh(sample_po)
                
                # Add sample items
                sample_items = [
                    {
                        "item_name": "Steel Rods",
                        "item_code": "STL001",
                        "quantity_ordered": 100.0,
                        "unit": "PCS",
                        "unit_price": 15.00
                    },
                    {
                        "item_name": "Aluminum Sheets",
                        "item_code": "ALU002",
                        "quantity_ordered": 50.0,
                        "unit": "SQM",
                        "unit_price": 25.00
                    }
                ]
                
                for item_data in sample_items:
                    item = models.POItem(
                        po_id=sample_po.id,
                        **item_data
                    )
                    db.add(item)
        
        db.commit()
        
        if created_users:
            print(f"✅ Sample users created: {', '.join(created_users)}")
        print("✅ Sample data seeded successfully")
        print("\nSample login credentials:")
        print("- PO Generator: po_gen / password123")
        print("- Factory Entry: factory / password123")
        print("- Accounts Admin: accounts / password123")
        
    except Exception as e:
        print(f"❌ Error seeding sample data: {e}")
        db.rollback()
    finally:
        db.close()

def check_database():
    """Check database connection and status"""
    try:
        # Test connection
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1"))
            print("✅ Database connection successful")
        
        # Check tables
        db = SessionLocal()
        try:
            user_count = db.query(models.User).count()
            po_count = db.query(models.PurchaseOrder).count()
            
            print(f"📊 Database Statistics:")
            print(f"   Users: {user_count}")
            print(f"   Purchase Orders: {po_count}")
            
            if user_count == 0:
                print("⚠️  No users found. Consider creating an admin user.")
            
        finally:
            db.close()
            
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return False
    
    return True

def backup_database():
    """Create database backup (SQLite only)"""
    if not DATABASE_URL.startswith("sqlite"):
        print("❌ Backup only supported for SQLite databases")
        return False
    
    try:
        import shutil
        db_path = DATABASE_URL.replace("sqlite:///", "")
        backup_path = f"{db_path}.backup.{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        shutil.copy2(db_path, backup_path)
        print(f"✅ Database backed up to: {backup_path}")
        return True
    except Exception as e:
        print(f"❌ Backup failed: {e}")
        return False

def main():
    parser = argparse.ArgumentParser(description="Database Management for PO Tracking System")
    parser.add_argument("command", choices=[
        "init", "reset", "check", "create-admin", "create-user", 
        "list-users", "seed", "backup"
    ], help="Command to execute")
    
    args = parser.parse_args()
    
    print("🗄️  PO Tracking System - Database Management")
    print("=" * 50)
    
    if args.command == "init":
        print("Initializing database...")
        if create_tables():
            create_admin_user()
    
    elif args.command == "reset":
        reset_database()
        create_admin_user()
    
    elif args.command == "check":
        check_database()
    
    elif args.command == "create-admin":
        create_admin_user()
    
    elif args.command == "create-user":
        create_user()
    
    elif args.command == "list-users":
        list_users()
    
    elif args.command == "seed":
        seed_sample_data()
    
    elif args.command == "backup":
        backup_database()

if __name__ == "__main__":
    main()