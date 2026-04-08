from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from core.database import DatabaseManager
from core.auth import AuthManager
from core.aws_client import AWSClient
from models import EC2Model

ec2_bp = Blueprint('ec2', __name__)
db = DatabaseManager.get_instance()
auth_mgr = AuthManager(db)
ec2_model = EC2Model(db)

@ec2_bp.route('/ec2')
def list():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    if not session.get('can_view_ec2'):
        flash('You do not have permission to view EC2')
        return redirect(url_for('dashboard.dashboard_view'))
    
    instances = ec2_model.get_all()
    
    aws_client = AWSClient.get_instance()
    for ec2 in instances:
        ec2['status'] = aws_client.get_ec2_status(ec2['instance_id'], ec2['region'])
    
    aws_connection = aws_client.test_connection()
    return render_template('ec2.html', instances=instances, aws_connection=aws_connection)

@ec2_bp.route('/ec2/add', methods=['POST'])
def add():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    if not session.get('can_add_ec2'):
        flash('You do not have permission to add EC2 instances')
        return redirect(url_for('ec2.list'))
    
    instance_id = request.form['instance_id']
    name = request.form['name']
    region = request.form['region']
    
    result = ec2_model.add(instance_id, name, region)
    flash(result['message'])
    
    if result['success']:
        auth_mgr.log_action(session['user_id'], 'add_ec2', f'Added EC2: {instance_id} - {name}')
    
    return redirect(url_for('ec2.list'))

@ec2_bp.route('/ec2/discover')
def discover():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    if not session.get('can_add_ec2'):
        flash('You do not have permission to add EC2 instances')
        return redirect(url_for('ec2.list'))
    
    aws_client = AWSClient.get_instance()
    added_count = 0
    
    try:
        from core.config import Config
        config = Config()
        region = config.AWS_DEFAULT_REGION if not session.get('region') else session.get('region')
        
        # Get AWS credentials from settings
        from models import SettingsModel
        db = DatabaseManager.get_instance(Config())
        settings = SettingsModel(db)
        creds = settings.get_aws_credentials()
        
        if creds and creds.get('region'):
            region = creds.get('region')
        
        # Describe all instances
        client = aws_client._get_ec2_client(region)
        response = client.describe_instances()
        
        for reservation in response.get('Reservations', []):
            for instance in reservation.get('Instances', []):
                instance_id = instance['InstanceId']
                name = next((tag['Value'] for tag in instance.get('Tags', []) if tag['Key'] == 'Name'), instance_id)
                
                # Check if already exists
                existing = ec2_model.get_all()
                if not any(e['instance_id'] == instance_id for e in existing):
                    result = ec2_model.add(instance_id, name, region)
                    if result['success']:
                        added_count += 1
        
        flash(f'Discovered and added {added_count} EC2 instances')
    except Exception as e:
        flash(f'Error discovering instances: {str(e)}')
    
    return redirect(url_for('ec2.list'))

@ec2_bp.route('/ec2/delete/<int:instance_id>')
def delete_instance(instance_id):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    if not session.get('can_delete_ec2'):
        flash('You do not have permission to delete EC2 instances')
        return redirect(url_for('ec2.list'))
    
    ec2 = ec2_model.get_by_id(instance_id)
    if ec2:
        auth_mgr.log_action(session['user_id'], 'delete_ec2', f'Deleted EC2: {ec2["instance_id"]} - {ec2["name"]}')
    
    ec2_model.delete(instance_id)
    flash('EC2 instance removed')
    
    return redirect(url_for('ec2.list'))

@ec2_bp.route('/ec2/start/<int:instance_id>')
def start(instance_id):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    if not session.get('can_start_ec2'):
        flash('You do not have permission to start EC2 instances')
        return redirect(url_for('ec2.list'))
    
    aws_client = AWSClient.get_instance()
    ec2 = ec2_model.get_by_id(instance_id)
    if ec2:
        result = aws_client.start_ec2(ec2['instance_id'], ec2['region'])
        if result['success']:
            auth_mgr.log_action(session['user_id'], 'start_ec2', 
                              resource_type='ec2', resource_id=ec2['instance_id'],
                              details=f"Started EC2: {ec2['name']}")
        flash(result['message'])
    else:
        flash('Instance not found')
    
    return redirect(url_for('ec2.list'))

@ec2_bp.route('/ec2/stop/<int:instance_id>')
def stop(instance_id):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    if not session.get('can_stop_ec2'):
        flash('You do not have permission to stop EC2 instances')
        return redirect(url_for('ec2.list'))
    
    aws_client = AWSClient.get_instance()
    ec2 = ec2_model.get_by_id(instance_id)
    if ec2:
        result = aws_client.stop_ec2(ec2['instance_id'], ec2['region'])
        if result['success']:
            auth_mgr.log_action(session['user_id'], 'stop_ec2',
                              resource_type='ec2', resource_id=ec2['instance_id'],
                              details=f"Stopped EC2: {ec2['name']}")
        flash(result['message'])
    else:
        flash('Instance not found')
    
    return redirect(url_for('ec2.list'))
