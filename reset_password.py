#!/usr/bin/env python3
import sys
import os
import argparse
import bcrypt

APP_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get('DB_PATH', os.path.join(APP_DIR, "instance", "app.db"))

def create_initial_db():
    import sqlite3
    
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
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
        CREATE TABLE IF NOT EXISTS logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            action TEXT NOT NULL,
            username TEXT,
            details TEXT,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    conn.commit()
    conn.close()
    return True

def reset_password(username, new_password, create_if_missing=False):
    import sqlite3
    
    if not os.path.exists(DB_PATH):
        print(f"Database not found at {DB_PATH}. Creating new database...")
        if not create_initial_db():
            print("Failed to create database. Check permissions.")
            return False
        print(f"Created new database at {DB_PATH}")
    elif not os.access(DB_PATH, os.W_OK):
        print(f"Database at {DB_PATH} is read-only.")
        print("Use DB_PATH environment variable to specify a writable location:")
        print(f"  DB_PATH=/path/to/writable.db python3 reset_password.py ...")
        return False
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("SELECT id, username FROM users WHERE username = ?", (username,))
    user = cursor.fetchone()
    
    pw_hash = bcrypt.hashpw(new_password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    if user:
        cursor.execute("UPDATE users SET password_hash = ? WHERE username = ?", (pw_hash, username))
        conn.commit()
        conn.close()
        print(f"Password for '{username}' has been reset successfully")
        return True
    elif create_if_missing:
        cursor.execute("""
            INSERT INTO users (username, password_hash, role, can_create_users, can_view_ec2, can_view_rds, can_view_logs)
            VALUES (?, ?, 'admin', 1, 1, 1, 1)
        """, (username, pw_hash))
        conn.commit()
        conn.close()
        print(f"Admin user '{username}' created with new password")
        return True
    else:
        conn.close()
        print(f"Error: User '{username}' not found. Use --create to create a new admin user.")
        return False

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Reset user password")
    parser.add_argument("username", help="Username to reset password for")
    parser.add_argument("password", help="New password")
    parser.add_argument("--create", action="store_true", help="Create user if they don't exist (creates admin)")
    
    args = parser.parse_args()
    reset_password(args.username, args.password, args.create)
