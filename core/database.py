import sqlite3
import os
from typing import Any, Optional, List, Dict
from contextlib import contextmanager

class DatabaseManager:
    _instance = None
    
    def __init__(self, config):
        self.config = config
        os.makedirs(os.path.dirname(self.config.DB_PATH), exist_ok=True) if os.path.dirname(self.config.DB_PATH) else None
    
    @classmethod
    def get_instance(cls, config=None):
        if cls._instance is None:
            if config is None:
                from .config import Config
                config = Config()
            cls._instance = cls(config)
        return cls._instance
    
    def get_connection(self):
        os.makedirs(os.path.dirname(self.config.DB_PATH) or '.', exist_ok=True)
        conn = sqlite3.connect(self.config.DB_PATH)
        conn.row_factory = sqlite3.Row
        return conn
    
    @contextmanager
    def get_cursor(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            yield cursor
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            cursor.close()
            conn.close()
    
    def execute(self, query: str, params: tuple = None) -> Optional[int]:
        with self.get_cursor() as cursor:
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            return cursor.lastrowid
    
    def fetch_one(self, query: str, params: tuple = None) -> Optional[Dict]:
        with self.get_cursor() as cursor:
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            row = cursor.fetchone()
            return dict(row) if row else None
    
    def fetch_all(self, query: str, params: tuple = None) -> List[Dict]:
        with self.get_cursor() as cursor:
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
    
    def init_database(self):
        conn = self.get_connection()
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
        cursor.close()
        conn.close()
