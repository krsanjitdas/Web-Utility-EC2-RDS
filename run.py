import os
import sys
from dotenv import load_dotenv

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

load_dotenv(os.path.join(BASE_DIR, '.env'))

os.environ['PYTHONPATH'] = BASE_DIR

from flask import Flask, jsonify
from flask_bcrypt import Bcrypt
from core.config import Config
from core.database import DatabaseManager
from core.auth import AuthManager

app = Flask(__name__)
app.config.from_object(Config)

os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)

bcrypt = Bcrypt(app)

db = DatabaseManager.get_instance(Config)
db.init_database()

auth_mgr = AuthManager(db)
auth_mgr.set_bcrypt(bcrypt)

settings_model = None

@app.before_request
def init_settings():
    global settings_model
    if settings_model is None:
        from models import SettingsModel
        settings_model = SettingsModel(db)

@app.context_processor
def inject_logo():
    if settings_model:
        logo = settings_model.get('logo')
    else:
        logo = None
    return dict(logo=logo)

_aws_connection_cache = None
_aws_connection_time = 0
_AWS_CACHE_TTL = 60

def clear_aws_cache():
    global _aws_connection_cache, _aws_connection_time
    _aws_connection_cache = None
    _aws_connection_time = 0

@app.context_processor
def inject_aws_connection():
    global _aws_connection_cache, _aws_connection_time
    import time
    if _aws_connection_cache is None or time.time() - _aws_connection_time > _AWS_CACHE_TTL:
        from core.aws_client import AWSClient
        aws_client = AWSClient.get_instance()
        _aws_connection_cache = aws_client.test_connection()
        _aws_connection_time = time.time()
    return dict(aws_connection=_aws_connection_cache)

@app.route('/api/aws/refresh', methods=['POST'])
def refresh_aws_connection():
    clear_aws_cache()
    from core.aws_client import AWSClient
    AWSClient._instance = None
    aws_client = AWSClient.get_instance()
    result = aws_client.test_connection()
    _aws_connection_cache = result
    import time
    _aws_connection_time = time.time()
    return jsonify(result)

from views.auth import auth_bp
from views.dashboard import dashboard_bp
from views.ec2 import ec2_bp
from views.rds import rds_bp
from views.logs import logs_bp
from views.profile import profile_bp
from views.users import users_bp

app.register_blueprint(auth_bp)
app.register_blueprint(dashboard_bp)
app.register_blueprint(ec2_bp)
app.register_blueprint(rds_bp)
app.register_blueprint(logs_bp)
app.register_blueprint(profile_bp)
app.register_blueprint(users_bp)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
