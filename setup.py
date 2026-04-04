#!/usr/bin/env python3
"""
Setup script for EC2/RDS Control Panel

Usage:
    python3 setup.py                    # Interactive setup
    python3 setup.py --admin <user> <pass>  # Non-interactive (creates admin)
    python3 setup.py --reset-password <user> <pass>  # Reset existing user password
"""

import sys
import os
import argparse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def create_database(db_path):
    """Create the database with all required tables."""
    import sqlite3
    
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    cursor.execute("PRAGMA foreign_keys = ON")
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            profile_picture TEXT DEFAULT NULL,
            role TEXT DEFAULT 'user',
            can_view_ec2 INTEGER DEFAULT 1,
            can_start_ec2 INTEGER DEFAULT 0,
            can_stop_ec2 INTEGER DEFAULT 0,
            can_add_ec2 INTEGER DEFAULT 0,
            can_delete_ec2 INTEGER DEFAULT 0,
            can_view_rds INTEGER DEFAULT 1,
            can_start_rds INTEGER DEFAULT 0,
            can_stop_rds INTEGER DEFAULT 0,
            can_add_rds INTEGER DEFAULT 0,
            can_delete_rds INTEGER DEFAULT 0,
            can_view_logs INTEGER DEFAULT 1,
            can_create_users INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ec2_instances (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            instance_id TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            region TEXT NOT NULL,
            user_id INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS rds_instances (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            instance_identifier TEXT UNIQUE NOT NULL,
            engine TEXT NOT NULL,
            region TEXT NOT NULL,
            user_id INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            action TEXT NOT NULL,
            resource_type TEXT DEFAULT NULL,
            resource_id TEXT DEFAULT NULL,
            details TEXT,
            ip_address TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS settings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            setting_key TEXT UNIQUE NOT NULL,
            setting_value TEXT,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    conn.commit()
    conn.close()
    
    print(f"Database created successfully at: {db_path}")
    return True

def create_admin_user(db_path, username, password):
    """Create an admin user with full permissions."""
    import bcrypt
    import sqlite3
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    cursor.execute("SELECT id FROM users WHERE username = ?", (username,))
    if cursor.fetchone():
        print(f"User '{username}' already exists. Use --reset-password to update password.")
        conn.close()
        return False
    
    pw_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    cursor.execute("""
        INSERT INTO users (username, password_hash, role, can_create_users, 
                          can_view_ec2, can_start_ec2, can_stop_ec2, can_add_ec2, can_delete_ec2,
                          can_view_rds, can_start_rds, can_stop_rds, can_add_rds, can_delete_rds,
                          can_view_logs)
        VALUES (?, ?, 'admin', 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1)
    """, (username, pw_hash))
    
    conn.commit()
    conn.close()
    
    print(f"Admin user '{username}' created successfully!")
    return True

def reset_user_password(db_path, username, password):
    """Reset password for an existing user."""
    import bcrypt
    import sqlite3
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    cursor.execute("SELECT id FROM users WHERE username = ?", (username,))
    user = cursor.fetchone()
    
    if not user:
        print(f"Error: User '{username}' not found")
        conn.close()
        return False
    
    pw_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    cursor.execute("UPDATE users SET password_hash = ? WHERE username = ?", (pw_hash, username))
    
    conn.commit()
    conn.close()
    
    print(f"Password for '{username}' has been reset successfully!")
    return True

def update_env_file(db_path):
    """Update .env file with DB_PATH if not already set."""
    env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.env')
    
    if os.path.exists(env_path):
        with open(env_path, 'r') as f:
            env_content = f.read()
        
        if 'DB_PATH=' in env_content:
            print(".env file already has DB_PATH set")
            return False
        
    with open(env_path, 'a') as f:
        f.write(f"\nDB_PATH={db_path}\n")
    
    print(f"Updated .env file with DB_PATH={db_path}")
    return True

def main():
    parser = argparse.ArgumentParser(description="EC2/RDS Control Panel Setup")
    parser.add_argument('--db-path', default='/tmp/web-utility.db',
                        help='Path for the database file')
    parser.add_argument('--admin', nargs=2, metavar=('USERNAME', 'PASSWORD'),
                        help='Create admin user (non-interactive)')
    parser.add_argument('--reset-password', nargs=2, metavar=('USERNAME', 'PASSWORD'),
                        help='Reset password for existing user')
    parser.add_argument('--skip-env', action='store_true',
                        help='Skip updating .env file')
    
    args = parser.parse_args()
    
    print("=" * 50)
    print("EC2/RDS Control Panel Setup")
    print("=" * 50)
    
    db_path = args.db_path
    
    if not os.path.exists(db_path):
        print(f"\nCreating new database at: {db_path}")
        create_database(db_path)
    else:
        print(f"\nUsing existing database at: {db_path}")
    
    if args.admin:
        username, password = args.admin
        if create_admin_user(db_path, username, password):
            if not args.skip_env:
                update_env_file(db_path)
            print(f"\nYou can now login with:")
            print(f"  Username: {username}")
            print(f"  Password: {password}")
    
    elif args.reset_password:
        username, password = args.reset_password
        reset_user_password(db_path, username, password)
    
    else:
        print("\nNo action specified. Use one of:")
        print("  --admin USERNAME PASSWORD   : Create admin user")
        print("  --reset-password USERNAME PASSWORD : Reset user password")
        print("\nOr run interactively:")
        print("  python3 setup.py --admin admin password123")

if __name__ == "__main__":
    main()
