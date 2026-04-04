from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from core.database import DatabaseManager
from core.aws_client import AWSClient
from models import LogModel

logs_bp = Blueprint('logs', __name__)
db = DatabaseManager.get_instance()
log_model = LogModel(db)

@logs_bp.route('/logs')
def list():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    if not session.get('can_view_logs'):
        flash('You do not have permission to view logs')
        return redirect(url_for('dashboard.dashboard_view'))
    
    action_filter = request.args.get('action', '')
    user_id = session['user_id']
    
    logs = log_model.get_by_user(user_id)
    
    if action_filter:
        logs = [log for log in logs if log['action'] == action_filter]
    
    aws_client = AWSClient.get_instance()
    aws_connection = aws_client.test_connection()
    return render_template('logs.html', logs=logs, action_filter=action_filter, aws_connection=aws_connection)

@logs_bp.route('/logs/truncate', methods=['POST'])
def truncate():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    if not session.get('is_admin'):
        flash('You do not have permission to truncate logs')
        return redirect(url_for('logs.list'))
    
    log_model.truncate_all()
    flash('All logs have been deleted', 'success')
    return redirect(url_for('logs.list'))
