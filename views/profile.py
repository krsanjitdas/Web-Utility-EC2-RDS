from flask import Blueprint, render_template, request, redirect, url_for, session, flash, send_from_directory, jsonify
import os
import boto3
from werkzeug.utils import secure_filename
from core.config import Config
from core.database import DatabaseManager
from core.auth import AuthManager
from core.aws_client import AWSClient
from models import SettingsModel

profile_bp = Blueprint('profile', __name__)
db = DatabaseManager.get_instance()
auth_mgr = AuthManager(db)
config = Config()
settings_model = SettingsModel(db)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in config.ALLOWED_EXTENSIONS

@profile_bp.route('/profile')
def view():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    user = auth_mgr.get_user(session['user_id'])
    aws_client = AWSClient.get_instance()
    aws_connection = aws_client.test_connection()
    return render_template('profile.html', user=user, aws_connection=aws_connection)

@profile_bp.route('/profile/password', methods=['POST'])
def change_password():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    old_password = request.form['old_password']
    new_password = request.form['new_password']
    
    result = auth_mgr.change_password(session['user_id'], old_password, new_password)
    flash(result['message'])
    
    return redirect(url_for('profile.view'))

@profile_bp.route('/profile/picture', methods=['POST'])
def upload_picture():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    if 'picture' not in request.files:
        flash('No file selected')
        return redirect(url_for('profile.view'))
    
    file = request.files['picture']
    if file.filename == '':
        flash('No file selected')
        return redirect(url_for('profile.view'))
    
    if file and allowed_file(file.filename):
        filename = f"user_{session['user_id']}_{secure_filename(file.filename)}"
        filepath = os.path.join(config.UPLOAD_FOLDER, filename)
        file.save(filepath)
        
        auth_mgr.update_profile_picture(session['user_id'], filename)
        flash('Profile picture updated')
    else:
        flash('Invalid file type')
    
    return redirect(url_for('profile.view'))

@profile_bp.route('/profile/picture/<filename>')
def get_picture(filename):
    return send_from_directory(config.UPLOAD_FOLDER, filename)

@profile_bp.route('/settings', methods=['GET', 'POST'])
def settings():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    if request.method == 'POST':
        if 'logo' in request.files and request.files['logo'].filename:
            file = request.files['logo']
            if allowed_file(file.filename):
                filename = f"logo_{secure_filename(file.filename)}"
                filepath = os.path.join(config.UPLOAD_FOLDER, filename)
                file.save(filepath)
                settings_model.set('logo', filename)
                flash('Logo updated successfully')
            else:
                flash('Invalid file type')
        return redirect(url_for('profile.settings'))
    
    logo = settings_model.get('logo')
    aws_client = AWSClient.get_instance()
    aws_connection = aws_client.test_connection()
    return render_template('settings.html', logo=logo, aws_connection=aws_connection)

@profile_bp.route('/uploads/<filename>')
def get_logo(filename):
    return send_from_directory(config.UPLOAD_FOLDER, filename)

@profile_bp.route('/settings/aws', methods=['POST'])
def update_aws_credentials():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    if not session.get('is_admin'):
        flash('Admin access required')
        return redirect(url_for('profile.view'))
    
    access_key = request.form.get('access_key', '').strip()
    secret_key = request.form.get('secret_key', '').strip()
    region = request.form.get('region', '').strip()
    
    if not access_key or not secret_key or not region:
        flash('All fields are required')
        return redirect(url_for('profile.settings'))
    
    settings_model.set_aws_credentials(access_key, secret_key, region)
    from core.aws_client import AWSClient
    AWSClient._instance = None
    flash('AWS credentials updated successfully')
    return redirect(url_for('profile.settings'))

@profile_bp.route('/settings/aws/test', methods=['POST'])
def test_aws_credentials():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Authentication required'}), 401
    
    if not session.get('is_admin'):
        return jsonify({'success': False, 'message': 'Admin access required'}), 403
    
    access_key = request.form.get('access_key', '').strip()
    secret_key = request.form.get('secret_key', '').strip()
    region = request.form.get('region', '').strip()
    
    if not access_key or not secret_key or not region:
        return jsonify({'success': False, 'message': 'All fields are required'})
    
    try:
        client = boto3.client(
            'ec2',
            aws_access_key_id=access_key,
            aws_secret_access_key=secret_key,
            region_name=region
        )
        client.describe_instances(MaxResults=5)
        return jsonify({'success': True, 'message': 'Connected to AWS successfully'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@profile_bp.route('/settings/aws/reconnect', methods=['POST'])
def reconnect_aws():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    from core.aws_client import AWSClient
    AWSClient._instance = None
    flash('AWS client reconnected')
    return redirect(url_for('profile.settings'))
