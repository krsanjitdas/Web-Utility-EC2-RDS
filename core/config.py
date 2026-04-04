import os
from dataclasses import dataclass, field
from typing import Set

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

@dataclass
class Config:
    SECRET_KEY: str = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
    DB_TYPE: str = 'sqlite'
    DB_PATH: str = os.environ.get('DB_PATH', os.path.join(BASE_DIR, 'instance', 'app.db'))
    AWS_ACCESS_KEY_ID: str = os.environ.get('AWS_ACCESS_KEY_ID', '')
    AWS_SECRET_ACCESS_KEY: str = os.environ.get('AWS_SECRET_ACCESS_KEY', '')
    AWS_DEFAULT_REGION: str = os.environ.get('AWS_DEFAULT_REGION', 'us-east-1')
    UPLOAD_FOLDER: str = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static', 'uploads')
    MAX_CONTENT_LENGTH: int = 16 * 1024 * 1024
    ALLOWED_EXTENSIONS: Set[str] = field(default_factory=lambda: {'png', 'jpg', 'jpeg', 'gif'})
