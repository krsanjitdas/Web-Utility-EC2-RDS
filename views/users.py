from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from core.database import DatabaseManager
from core.auth import AuthManager
from core.aws_client import AWSClient

users_bp = Blueprint('users', __name__)
db = DatabaseManager.get_instance()
auth_mgr = AuthManager(db)

@users_bp.route('/users')
def list():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    if not session.get('can_create_users'):
        flash('You do not have permission to view this page')
        return redirect(url_for('dashboard.dashboard_view'))
    
    users = auth_mgr.get_all_users()
    aws_client = AWSClient.get_instance()
    aws_connection = aws_client.test_connection()
    return render_template('users.html', users=users, aws_connection=aws_connection)

@users_bp.route('/users/edit/<int:user_id>')
def edit(user_id):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    if not session.get('can_create_users'):
        flash('You do not have permission to edit users')
        return redirect(url_for('dashboard.dashboard_view'))
    
    user = auth_mgr.get_user_by_id(user_id)
    if not user:
        flash('User not found')
        return redirect(url_for('users.list'))
    
    users = auth_mgr.get_all_users()
    aws_client = AWSClient.get_instance()
    aws_connection = aws_client.test_connection()
    return render_template('users.html', users=users, edit_user=user, aws_connection=aws_connection)

@users_bp.route('/users/update', methods=['POST'])
def update():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    if not session.get('can_create_users'):
        flash('You do not have permission to update users')
        return redirect(url_for('dashboard.dashboard_view'))
    
    user_id = int(request.form['user_id'])
    role = request.form.get('role')
    can_view_ec2 = 1 if request.form.get('can_view_ec2') else 0
    can_start_ec2 = 1 if request.form.get('can_start_ec2') else 0
    can_stop_ec2 = 1 if request.form.get('can_stop_ec2') else 0
    can_add_ec2 = 1 if request.form.get('can_add_ec2') else 0
    can_delete_ec2 = 1 if request.form.get('can_delete_ec2') else 0
    can_view_rds = 1 if request.form.get('can_view_rds') else 0
    can_start_rds = 1 if request.form.get('can_start_rds') else 0
    can_stop_rds = 1 if request.form.get('can_stop_rds') else 0
    can_add_rds = 1 if request.form.get('can_add_rds') else 0
    can_delete_rds = 1 if request.form.get('can_delete_rds') else 0
    can_view_logs = 1 if request.form.get('can_view_logs') else 0
    can_create_users = 1 if request.form.get('can_create_users') else 0
    
    result = auth_mgr.update_user(user_id, role, can_view_ec2, can_start_ec2, can_stop_ec2, can_add_ec2, can_delete_ec2,
                                  can_view_rds, can_start_rds, can_stop_rds, can_add_rds, can_delete_rds,
                                  can_view_logs, can_create_users)
    flash(result['message'])
    
    if result['success']:
        auth_mgr.log_action(session['user_id'], 'update_user', f'Updated user ID: {user_id}')
    
    return redirect(url_for('users.list'))

@users_bp.route('/users/reset-password', methods=['POST'])
def reset_password():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    if not session.get('can_create_users'):
        flash('You do not have permission to reset passwords')
        return redirect(url_for('dashboard.dashboard_view'))
    
    user_id = int(request.form['user_id'])
    new_password = request.form.get('new_password', 'password123')
    
    result = auth_mgr.update_user_password(user_id, new_password)
    flash(result['message'])
    
    if result['success']:
        auth_mgr.log_action(session['user_id'], 'reset_password', f'Reset password for user ID: {user_id}')
    
    return redirect(url_for('users.list'))

@users_bp.route('/users/create', methods=['POST'])
def create():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    if not session.get('can_create_users'):
        flash('You do not have permission to create users')
        return redirect(url_for('dashboard.dashboard_view'))
    
    username = request.form['username']
    password = request.form['password']
    role = request.form.get('role', 'user')
    can_view_ec2 = 1 if request.form.get('can_view_ec2') else 0
    can_start_ec2 = 1 if request.form.get('can_start_ec2') else 0
    can_stop_ec2 = 1 if request.form.get('can_stop_ec2') else 0
    can_add_ec2 = 1 if request.form.get('can_add_ec2') else 0
    can_delete_ec2 = 1 if request.form.get('can_delete_ec2') else 0
    can_view_rds = 1 if request.form.get('can_view_rds') else 0
    can_start_rds = 1 if request.form.get('can_start_rds') else 0
    can_stop_rds = 1 if request.form.get('can_stop_rds') else 0
    can_add_rds = 1 if request.form.get('can_add_rds') else 0
    can_delete_rds = 1 if request.form.get('can_delete_rds') else 0
    can_view_logs = 1 if request.form.get('can_view_logs') else 0
    can_create_users = 1 if request.form.get('can_create_users') else 0
    
    result = auth_mgr.create_user(username, password, role, 
                                  can_view_ec2, can_start_ec2, can_stop_ec2, can_add_ec2, can_delete_ec2,
                                  can_view_rds, can_start_rds, can_stop_rds, can_add_rds, can_delete_rds,
                                  can_view_logs, can_create_users)
    flash(result['message'])
    
    if result['success']:
        auth_mgr.log_action(session['user_id'], 'create_user', f'Created user: {username}')
    
    return redirect(url_for('users.list'))

@users_bp.route('/users/delete/<int:user_id>')
def delete(user_id):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    if not session.get('can_create_users'):
        flash('You do not have permission to delete users')
        return redirect(url_for('dashboard.dashboard_view'))
    
    if auth_mgr.delete_user(user_id):
        flash('User deleted')
        auth_mgr.log_action(session['user_id'], 'delete_user', f'Deleted user ID: {user_id}')
    else:
        flash('Cannot delete yourself')
    
    return redirect(url_for('users.list'))
