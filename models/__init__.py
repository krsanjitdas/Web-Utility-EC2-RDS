from dataclasses import dataclass
from typing import List, Dict, Optional

class EC2Model:
    def __init__(self, db_manager):
        self.db = db_manager
    
    def add(self, instance_id: str, name: str, region: str, user_id: int = None) -> Dict:
        try:
            self.db.execute(
                "INSERT INTO ec2_instances (instance_id, name, region, user_id) VALUES (?, ?, ?, ?)",
                (instance_id, name, region, user_id)
            )
            return {'success': True, 'message': 'EC2 instance added'}
        except Exception as e:
            if 'Duplicate' in str(e):
                return {'success': False, 'message': 'Instance ID already exists'}
            return {'success': False, 'message': str(e)}
    
    def get_all(self, user_id: int = None) -> List[Dict]:
        return self.db.fetch_all(
            "SELECT * FROM ec2_instances ORDER BY created_at DESC"
        )
    
    def delete(self, instance_id: int, user_id: int = None) -> bool:
        self.db.execute(
            "DELETE FROM ec2_instances WHERE id = ?",
            (instance_id,)
        )
        return True
    
    def get_by_id(self, instance_id: int, user_id: int = None) -> Optional[Dict]:
        return self.db.fetch_one(
            "SELECT * FROM ec2_instances WHERE id = ?",
            (instance_id,)
        )

class RDSModel:
    def __init__(self, db_manager):
        self.db = db_manager
    
    def add(self, instance_identifier: str, engine: str, region: str, user_id: int = None) -> Dict:
        try:
            self.db.execute(
                "INSERT INTO rds_instances (instance_identifier, engine, region, user_id) VALUES (?, ?, ?, ?)",
                (instance_identifier, engine, region, user_id)
            )
            return {'success': True, 'message': 'RDS instance added'}
        except Exception as e:
            if 'Duplicate' in str(e):
                return {'success': False, 'message': 'Instance identifier already exists'}
            return {'success': False, 'message': str(e)}
    
    def get_all(self, user_id: int = None) -> List[Dict]:
        return self.db.fetch_all(
            "SELECT * FROM rds_instances ORDER BY created_at DESC"
        )
    
    def delete(self, instance_id: int, user_id: int = None) -> bool:
        self.db.execute(
            "DELETE FROM rds_instances WHERE id = ?",
            (instance_id,)
        )
        return True
    
    def get_by_id(self, instance_id: int, user_id: int = None) -> Optional[Dict]:
        return self.db.fetch_one(
            "SELECT * FROM rds_instances WHERE id = ?",
            (instance_id,)
        )

class LogModel:
    def __init__(self, db_manager):
        self.db = db_manager
    
    def get_all(self, limit: int = 100) -> List[Dict]:
        return self.db.fetch_all(
            "SELECT l.*, u.username FROM logs l "
            "LEFT JOIN users u ON l.user_id = u.id "
            "ORDER BY l.created_at DESC LIMIT ?",
            (limit,)
        )
    
    def get_by_user(self, user_id: int, limit: int = 50) -> List[Dict]:
        return self.db.fetch_all(
            "SELECT l.*, u.username FROM logs l "
            "LEFT JOIN users u ON l.user_id = u.id "
            "WHERE l.user_id = ? ORDER BY l.created_at DESC LIMIT ?",
            (user_id, limit)
        )
    
    def truncate_all(self) -> bool:
        self.db.execute("DELETE FROM logs")
        return True

class SettingsModel:
    def __init__(self, db_manager):
        self.db = db_manager
    
    def get(self, key: str) -> Optional[str]:
        result = self.db.fetch_one(
            "SELECT setting_value FROM settings WHERE setting_key = ?",
            (key,)
        )
        return result['setting_value'] if result else None
    
    def set(self, key: str, value: str) -> bool:
        self.db.execute(
            "INSERT OR REPLACE INTO settings (setting_key, setting_value) VALUES (?, ?)",
            (key, value)
        )
        return True
    
    def get_aws_credentials(self) -> Optional[Dict]:
        access_key = self.get('aws_access_key_id')
        secret_key = self.get('aws_secret_access_key')
        region = self.get('aws_default_region')
        if access_key:
            return {'access_key': access_key, 'secret_key': secret_key, 'region': region}
        return None
    
    def set_aws_credentials(self, access_key: str, secret_key: str, region: str) -> bool:
        self.set('aws_access_key_id', access_key)
        self.set('aws_secret_access_key', secret_key)
        self.set('aws_default_region', region)
        return True
