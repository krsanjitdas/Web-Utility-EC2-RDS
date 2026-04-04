from flask import Blueprint, render_template, redirect, url_for, session, flash
from core.database import DatabaseManager
from core.auth import AuthManager
from core.aws_client import AWSClient
from models import EC2Model, RDSModel, SettingsModel

dashboard_bp = Blueprint('dashboard', __name__)
db = DatabaseManager.get_instance()
auth_mgr = AuthManager(db)
ec2_model = EC2Model(db)
rds_model = RDSModel(db)
settings_model = SettingsModel(db)

@dashboard_bp.route('/dashboard')
def dashboard_view():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    aws_client = AWSClient.get_instance()
    ec2_instances = ec2_model.get_all()
    rds_instances = rds_model.get_all()
    
    for ec2 in ec2_instances:
        ec2['status'] = aws_client.get_ec2_status(ec2['instance_id'], ec2['region'])
    
    for rds in rds_instances:
        rds['status'] = aws_client.get_rds_status(rds['instance_identifier'], rds['region'])
    
    logo = settings_model.get('logo')
    aws_connection = aws_client.test_connection()
    
    return render_template('dashboard.html',
                         ec2_instances=ec2_instances,
                         rds_instances=rds_instances,
                         aws_connection=aws_connection)
