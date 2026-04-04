from flask_bcrypt import Bcrypt
from flask import session, request
from typing import Optional, Dict, List

class AuthManager:
    def __init__(self, db_manager):
        self.db = db_manager
        self.bcrypt = Bcrypt(None)
    
    def set_bcrypt(self, bcrypt_instance):
        self.bcrypt = bcrypt_instance
    
    def register(self, username: str, password: str) -> Dict:
        if not username or not password:
            return {'success': False, 'message': 'All fields required'}
        
        pw_hash = self.bcrypt.generate_password_hash(password).decode('utf-8')
        
        try:
            self.db.execute(
                "INSERT INTO users (username, password_hash) VALUES (?, ?)",
                (username, pw_hash)
            )
            return {'success': True, 'message': 'Registration successful'}
        except Exception as e:
            if 'Duplicate' in str(e):
                return {'success': False, 'message': 'Username already exists'}
            return {'success': False, 'message': str(e)}
    
    def login(self, username: str, password: str) -> Dict:
        user = self.db.fetch_one(
            "SELECT * FROM users WHERE username = ?",
            (username,)
        )
        
        if user and self.bcrypt.check_password_hash(user['password_hash'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['profile_picture'] = user.get('profile_picture')
            session['role'] = user.get('role', 'user')
            session['is_admin'] = user.get('role') == 'admin'
            session['can_view_ec2'] = user.get('can_view_ec2', 1)
            session['can_start_ec2'] = user.get('can_start_ec2', 0)
            session['can_stop_ec2'] = user.get('can_stop_ec2', 0)
            session['can_add_ec2'] = user.get('can_add_ec2', 0)
            session['can_delete_ec2'] = user.get('can_delete_ec2', 0)
            session['can_view_rds'] = user.get('can_view_rds', 1)
            session['can_start_rds'] = user.get('can_start_rds', 0)
            session['can_stop_rds'] = user.get('can_stop_rds', 0)
            session['can_add_rds'] = user.get('can_add_rds', 0)
            session['can_delete_rds'] = user.get('can_delete_rds', 0)
            session['can_view_logs'] = user.get('can_view_logs', 1)
            session['can_create_users'] = user.get('can_create_users', 0)
            
            self.log_action(user['id'], 'login', 'User logged in')
            return {'success': True, 'user': user}
        
        return {'success': False, 'message': 'Invalid credentials'}
    
    def create_user(self, username: str, password: str, role: str = 'user',
                    can_view_ec2: int = 1, can_start_ec2: int = 0, can_stop_ec2: int = 0, can_add_ec2: int = 0, can_delete_ec2: int = 0,
                    can_view_rds: int = 1, can_start_rds: int = 0, can_stop_rds: int = 0, can_add_rds: int = 0, can_delete_rds: int = 0,
                    can_view_logs: int = 1, can_create_users: int = 0) -> Dict:
        if not username or not password:
            return {'success': False, 'message': 'All fields required'}
        
        pw_hash = self.bcrypt.generate_password_hash(password).decode('utf-8')
        
        try:
            self.db.execute(
                "INSERT INTO users (username, password_hash, role, can_view_ec2, can_start_ec2, can_stop_ec2, can_add_ec2, can_delete_ec2, can_view_rds, can_start_rds, can_stop_rds, can_add_rds, can_delete_rds, can_view_logs, can_create_users) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (username, pw_hash, role, can_view_ec2, can_start_ec2, can_stop_ec2, can_add_ec2, can_delete_ec2, can_view_rds, can_start_rds, can_stop_rds, can_add_rds, can_delete_rds, can_view_logs, can_create_users)
            )
            return {'success': True, 'message': f'User {username} created with {role} role'}
        except Exception as e:
            if 'Duplicate' in str(e):
                return {'success': False, 'message': 'Username already exists'}
            return {'success': False, 'message': str(e)}
    
    def get_all_users(self) -> List[Dict]:
        return self.db.fetch_all(
            "SELECT id, username, role, can_view_ec2, can_start_ec2, can_stop_ec2, can_add_ec2, can_delete_ec2, can_view_rds, can_start_rds, can_stop_rds, can_add_rds, can_delete_rds, can_view_logs, can_create_users, created_at FROM users ORDER BY created_at DESC"
        )
    
    def get_user_by_id(self, user_id: int) -> Optional[Dict]:
        return self.db.fetch_one(
            "SELECT id, username, role, can_view_ec2, can_start_ec2, can_stop_ec2, can_add_ec2, can_delete_ec2, can_view_rds, can_start_rds, can_stop_rds, can_add_rds, can_delete_rds, can_view_logs, can_create_users, created_at FROM users WHERE id = ?",
            (user_id,)
        )
    
    def update_user(self, user_id: int, role: str = None,
                    can_view_ec2: int = None, can_start_ec2: int = None, can_stop_ec2: int = None, can_add_ec2: int = None, can_delete_ec2: int = None,
                    can_view_rds: int = None, can_start_rds: int = None, can_stop_rds: int = None, can_add_rds: int = None, can_delete_rds: int = None,
                    can_view_logs: int = None, can_create_users: int = None) -> Dict:
        user = self.db.fetch_one("SELECT * FROM users WHERE id = ?", (user_id,))
        if not user:
            return {'success': False, 'message': 'User not found'}
        
        updates = []
        params = []
        
        if role is not None:
            updates.append("role = ?")
            params.append(role)
        if can_view_ec2 is not None:
            updates.append("can_view_ec2 = ?")
            params.append(can_view_ec2)
        if can_start_ec2 is not None:
            updates.append("can_start_ec2 = ?")
            params.append(can_start_ec2)
        if can_stop_ec2 is not None:
            updates.append("can_stop_ec2 = ?")
            params.append(can_stop_ec2)
        if can_add_ec2 is not None:
            updates.append("can_add_ec2 = ?")
            params.append(can_add_ec2)
        if can_delete_ec2 is not None:
            updates.append("can_delete_ec2 = ?")
            params.append(can_delete_ec2)
        if can_view_rds is not None:
            updates.append("can_view_rds = ?")
            params.append(can_view_rds)
        if can_start_rds is not None:
            updates.append("can_start_rds = ?")
            params.append(can_start_rds)
        if can_stop_rds is not None:
            updates.append("can_stop_rds = ?")
            params.append(can_stop_rds)
        if can_add_rds is not None:
            updates.append("can_add_rds = ?")
            params.append(can_add_rds)
        if can_delete_rds is not None:
            updates.append("can_delete_rds = ?")
            params.append(can_delete_rds)
        if can_view_logs is not None:
            updates.append("can_view_logs = ?")
            params.append(can_view_logs)
        if can_create_users is not None:
            updates.append("can_create_users = ?")
            params.append(can_create_users)
        
        if updates:
            params.append(user_id)
            query = f"UPDATE users SET {', '.join(updates)} WHERE id = ?"
            self.db.execute(query, tuple(params))
            return {'success': True, 'message': 'User updated successfully'}
        
        return {'success': False, 'message': 'No changes to update'}
    
    def update_user_password(self, user_id: int, new_password: str) -> Dict:
        user = self.db.fetch_one("SELECT * FROM users WHERE id = ?", (user_id,))
        if not user:
            return {'success': False, 'message': 'User not found'}
        
        new_hash = self.bcrypt.generate_password_hash(new_password).decode('utf-8')
        self.db.execute("UPDATE users SET password_hash = ? WHERE id = ?", (new_hash, user_id))
        return {'success': True, 'message': 'Password updated successfully'}
    
    def delete_user(self, user_id: int) -> bool:
        if user_id == session.get('user_id'):
            return False
        self.db.execute("DELETE FROM users WHERE id = ?", (user_id,))
        return True
    
    def logout(self):
        if 'user_id' in session:
            self.log_action(session['user_id'], 'logout', 'User logged out')
        session.clear()
    
    def change_password(self, user_id: int, old_password: str, new_password: str) -> Dict:
        user = self.db.fetch_one("SELECT * FROM users WHERE id = ?", (user_id,))
        
        if not user:
            return {'success': False, 'message': 'User not found'}
        
        if not self.bcrypt.check_password_hash(user['password_hash'], old_password):
            return {'success': False, 'message': 'Current password is incorrect'}
        
        new_hash = self.bcrypt.generate_password_hash(new_password).decode('utf-8')
        self.db.execute(
            "UPDATE users SET password_hash = ? WHERE id = ?",
            (new_hash, user_id)
        )
        
        self.log_action(user_id, 'password_change', 'Password changed successfully')
        return {'success': True, 'message': 'Password changed successfully'}
    
    def update_profile_picture(self, user_id: int, filename: str) -> bool:
        self.db.execute(
            "UPDATE users SET profile_picture = ? WHERE id = ?",
            (filename, user_id)
        )
        session['profile_picture'] = filename
        return True
    
    def get_user(self, user_id: int) -> Optional[Dict]:
        return self.db.fetch_one("SELECT * FROM users WHERE id = ?", (user_id,))
    
    def log_action(self, user_id: int, action: str, details: str = '', 
                   resource_type: str = None, resource_id: str = None):
        ip = request.remote_addr if request else None
        self.db.execute(
            "INSERT INTO logs (user_id, action, resource_type, resource_id, details, ip_address) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (user_id, action, resource_type, resource_id, details, ip)
        )
    
    def get_user_logs(self, user_id: int, limit: int = 50) -> List[Dict]:
        return self.db.fetch_all(
            "SELECT l.*, u.username FROM logs l "
            "LEFT JOIN users u ON l.user_id = u.id "
            "WHERE l.user_id = ? ORDER BY l.created_at DESC LIMIT ?",
            (user_id, limit)
        )
    
    def get_all_logs(self, limit: int = 100) -> List[Dict]:
        return self.db.fetch_all(
            "SELECT l.*, u.username FROM logs l "
            "LEFT JOIN users u ON l.user_id = u.id "
            "ORDER BY l.created_at DESC LIMIT ?",
            (limit,)
        )
