import os
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

from flask import Flask
from flask_bcrypt import Bcrypt
from app.core.config import Config
from app.core.database import DatabaseManager
from app.core.auth import AuthManager

app = Flask(__name__)
app.config.from_object(Config)

os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)

bcrypt = Bcrypt(app)

db = DatabaseManager.get_instance(Config)
db.init_database()

auth_mgr = AuthManager(db)
auth_mgr.set_bcrypt(bcrypt)

from app.views.auth import auth_bp
from app.views.dashboard import dashboard_bp
from app.views.ec2 import ec2_bp
from app.views.rds import rds_bp
from app.views.logs import logs_bp
from app.views.profile import profile_bp

app.register_blueprint(auth_bp)
app.register_blueprint(dashboard_bp)
app.register_blueprint(ec2_bp)
app.register_blueprint(rds_bp)
app.register_blueprint(logs_bp)
app.register_blueprint(profile_bp)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
