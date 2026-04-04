from flask import Blueprint, render_template, request, redirect, url_for, session, flash, send_from_directory
import os
from werkzeug.utils import secure_filename
from core.config import Config
from core.database import DatabaseManager
from core.auth import AuthManager
from models import EC2Model, RDSModel, LogModel, SettingsModel

auth_bp = Blueprint('auth', __name__)
db = DatabaseManager.get_instance()
auth_mgr = AuthManager(db)
config = Config()

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in config.ALLOWED_EXTENSIONS

@auth_bp.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard.dashboard_view'))
    return redirect(url_for('auth.login'))

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        result = auth_mgr.register(username, password)
        if result['success']:
            flash('Registration successful! Please login.')
            return redirect(url_for('auth.login'))
        else:
            flash(result['message'])
    return render_template('register.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        result = auth_mgr.login(username, password)
        if result['success']:
            return redirect(url_for('dashboard.dashboard_view'))
        else:
            flash(result['message'])
    return render_template('login.html')

@auth_bp.route('/logout')
def logout():
    auth_mgr.logout()
    flash('You have been logged out.')
    return redirect(url_for('auth.login'))
