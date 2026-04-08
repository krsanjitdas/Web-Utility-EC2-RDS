from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from core.database import DatabaseManager
from core.auth import AuthManager
from core.aws_client import AWSClient
from models import RDSModel

rds_bp = Blueprint('rds', __name__)
db = DatabaseManager.get_instance()
auth_mgr = AuthManager(db)
rds_model = RDSModel(db)

@rds_bp.route('/rds')
def list():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    if not session.get('can_view_rds'):
        flash('You do not have permission to view RDS')
        return redirect(url_for('dashboard.dashboard_view'))
    
    instances = rds_model.get_all()
    
    aws_client = AWSClient.get_instance()
    for rds in instances:
        rds['status'] = aws_client.get_rds_status(rds['instance_identifier'], rds['region'])
    
    aws_connection = aws_client.test_connection()
    return render_template('rds.html', instances=instances, aws_connection=aws_connection)

@rds_bp.route('/rds/add', methods=['POST'])
def add():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    if not session.get('can_add_rds'):
        flash('You do not have permission to add RDS instances')
        return redirect(url_for('rds.list'))
    
    instance_identifier = request.form['instance_identifier']
    engine = request.form['engine']
    region = request.form['region']
    
    result = rds_model.add(instance_identifier, engine, region)
    flash(result['message'])
    
    if result['success']:
        auth_mgr.log_action(session['user_id'], 'add_rds', f'Added RDS: {instance_identifier} - {engine}')
    
    return redirect(url_for('rds.list'))

@rds_bp.route('/rds/discover')
def discover():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    if not session.get('can_add_rds'):
        flash('You do not have permission to add RDS instances')
        return redirect(url_for('rds.list'))
    
    aws_client = AWSClient.get_instance()
    added_count = 0
    
    try:
        from core.config import Config
        from models import SettingsModel
        db = DatabaseManager.get_instance(Config())
        settings = SettingsModel(db)
        creds = settings.get_aws_credentials()
        
        region = 'ap-south-1'
        if creds and creds.get('region'):
            region = creds.get('region')
        
        client = aws_client._get_rds_client(region)
        response = client.describe_db_instances()
        
        for instance in response.get('DBInstances', []):
            instance_identifier = instance['DBInstanceIdentifier']
            engine = instance.get('Engine', 'unknown')
            
            existing = rds_model.get_all()
            if not any(e['instance_identifier'] == instance_identifier for e in existing):
                result = rds_model.add(instance_identifier, engine, region)
                if result['success']:
                    added_count += 1
        
        flash(f'Discovered and added {added_count} RDS instances')
    except Exception as e:
        flash(f'Error discovering instances: {str(e)}')
    
    return redirect(url_for('rds.list'))

@rds_bp.route('/rds/delete/<int:instance_id>')
def delete_instance(instance_id):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    if not session.get('can_delete_rds'):
        flash('You do not have permission to delete RDS instances')
        return redirect(url_for('rds.list'))
    
    rds = rds_model.get_by_id(instance_id)
    if rds:
        auth_mgr.log_action(session['user_id'], 'delete_rds', f'Deleted RDS: {rds["instance_identifier"]} - {rds["engine"]}')
    
    rds_model.delete(instance_id)
    flash('RDS instance removed')
    
    return redirect(url_for('rds.list'))

@rds_bp.route('/rds/start/<int:instance_id>')
def start(instance_id):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    if not session.get('can_start_rds'):
        flash('You do not have permission to start RDS instances')
        return redirect(url_for('rds.list'))
    
    aws_client = AWSClient.get_instance()
    rds = rds_model.get_by_id(instance_id)
    if rds:
        result = aws_client.start_rds(rds['instance_identifier'], rds['region'])
        if result['success']:
            auth_mgr.log_action(session['user_id'], 'start_rds',
                              resource_type='rds', resource_id=rds['instance_identifier'],
                              details=f"Started RDS: {rds['engine']}")
        flash(result['message'])
    else:
        flash('Instance not found')
    
    return redirect(url_for('rds.list'))

@rds_bp.route('/rds/stop/<int:instance_id>')
def stop(instance_id):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    if not session.get('can_stop_rds'):
        flash('You do not have permission to stop RDS instances')
        return redirect(url_for('rds.list'))
    
    aws_client = AWSClient.get_instance()
    rds = rds_model.get_by_id(instance_id)
    if rds:
        result = aws_client.stop_rds(rds['instance_identifier'], rds['region'])
        if result['success']:
            auth_mgr.log_action(session['user_id'], 'stop_rds',
                              resource_type='rds', resource_id=rds['instance_identifier'],
                              details=f"Stopped RDS: {rds['engine']}")
        flash(result['message'])
    else:
        flash('Instance not found')
    
    return redirect(url_for('rds.list'))
