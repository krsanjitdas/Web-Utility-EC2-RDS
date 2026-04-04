import boto3
import time
from typing import Optional, Dict, List

class AWSClient:
    _instance = None
    _cache: Dict[str, tuple] = {}
    _cache_ttl = 30
    
    def __init__(self, access_key: str, secret_key: str, region: str):
        self.access_key = access_key
        self.secret_key = secret_key
        self.region = region
    
    def _get_cache(self, key: str) -> Optional[str]:
        if key in self._cache:
            value, timestamp = self._cache[key]
            if time.time() - timestamp < self._cache_ttl:
                return value
            del self._cache[key]
        return None
    
    def _set_cache(self, key: str, value: str):
        self._cache[key] = (value, time.time())
    
    def invalidate_cache(self, instance_id: str, region: str = None):
        key = f"ec2_{instance_id}_{region or self.region}"
        if key in self._cache:
            del self._cache[key]
        key = f"rds_{instance_id}_{region or self.region}"
        if key in self._cache:
            del self._cache[key]
    
    @classmethod
    def get_instance(cls, access_key: str = None, secret_key: str = None, region: str = None):
        from .config import Config
        config = Config()
        
        if access_key is None:
            from core.database import DatabaseManager
            from models import SettingsModel
            db = DatabaseManager.get_instance()
            settings = SettingsModel(db)
            creds = settings.get_aws_credentials()
            if creds and creds.get('access_key'):
                access_key = creds.get('access_key')
                secret_key = creds.get('secret_key')
                region = creds.get('region') or config.AWS_DEFAULT_REGION
            else:
                access_key = config.AWS_ACCESS_KEY_ID
                secret_key = config.AWS_SECRET_ACCESS_KEY
                region = region or config.AWS_DEFAULT_REGION
        else:
            region = region or config.AWS_DEFAULT_REGION
        
        if cls._instance is None:
            cls._instance = cls(access_key, secret_key, region)
        return cls._instance
    
    def _get_ec2_client(self, region: str = None):
        return boto3.client(
            'ec2',
            aws_access_key_id=self.access_key,
            aws_secret_access_key=self.secret_key,
            region_name=region or self.region
        )
    
    def _get_rds_client(self, region: str = None):
        return boto3.client(
            'rds',
            aws_access_key_id=self.access_key,
            aws_secret_access_key=self.secret_key,
            region_name=region or self.region
        )
    
    def get_ec2_status(self, instance_id: str, region: str = None) -> Optional[str]:
        cache_key = f"ec2_{instance_id}_{region or self.region}"
        cached = self._get_cache(cache_key)
        if cached and not cached.startswith('error:'):
            return cached
        try:
            client = self._get_ec2_client(region)
            response = client.describe_instances(
                Filters=[{'Name': 'instance-id', 'Values': [instance_id]}]
            )
            for reservation in response.get('Reservations', []):
                for instance in reservation.get('Instances', []):
                    status = instance.get('State', {}).get('Name', 'unknown')
                    self._set_cache(cache_key, status)
                    return status
            return 'not_found'
        except Exception as e:
            return f"error: {str(e)}"
    
    def start_ec2(self, instance_id: str, region: str = None) -> Dict:
        try:
            self.invalidate_cache(instance_id, region)
            client = self._get_ec2_client(region)
            response = client.start_instances(InstanceIds=[instance_id])
            state = response.get('StartingInstances', [{}])[0].get('CurrentState', {}).get('Name', 'pending')
            return {'success': True, 'message': f'Starting EC2 instance {instance_id}', 'aws_state': state, 'aws_response': response}
        except Exception as e:
            return {'success': False, 'message': str(e), 'aws_state': 'error'}
    
    def stop_ec2(self, instance_id: str, region: str = None) -> Dict:
        try:
            self.invalidate_cache(instance_id, region)
            client = self._get_ec2_client(region)
            response = client.stop_instances(InstanceIds=[instance_id])
            state = response.get('StoppingInstances', [{}])[0].get('CurrentState', {}).get('Name', 'stopping')
            return {'success': True, 'message': f'Stopping EC2 instance {instance_id}', 'aws_state': state, 'aws_response': response}
        except Exception as e:
            return {'success': False, 'message': str(e), 'aws_state': 'error'}
    
    def get_rds_status(self, instance_identifier: str, region: str = None) -> Optional[str]:
        cache_key = f"rds_{instance_identifier}_{region or self.region}"
        cached = self._get_cache(cache_key)
        if cached:
            return cached
        try:
            client = self._get_rds_client(region)
            response = client.describe_db_instances(DBInstanceIdentifier=instance_identifier)
            instance = response.get('DBInstances', [{}])[0]
            status = instance.get('DBInstanceStatus', 'unknown')
            self._set_cache(cache_key, status)
            return status
        except Exception as e:
            return f"error: {str(e)}"
    
    def start_rds(self, instance_identifier: str, region: str = None) -> Dict:
        try:
            self.invalidate_cache(instance_identifier, region)
            client = self._get_rds_client(region)
            client.start_db_instance(DBInstanceIdentifier=instance_identifier)
            return {'success': True, 'message': f'Starting RDS instance {instance_identifier}', 'aws_response': {'status': 'starting'}}
        except Exception as e:
            return {'success': False, 'message': str(e), 'aws_response': {'error': str(e)}}
    
    def stop_rds(self, instance_identifier: str, region: str = None) -> Dict:
        try:
            self.invalidate_cache(instance_identifier, region)
            client = self._get_rds_client(region)
            client.stop_db_instance(DBInstanceIdentifier=instance_identifier)
            return {'success': True, 'message': f'Stopping RDS instance {instance_identifier}', 'aws_response': {'status': 'stopping'}}
        except Exception as e:
            return {'success': False, 'message': str(e), 'aws_response': {'error': str(e)}}
    
    def test_connection(self) -> Dict:
        try:
            client = self._get_ec2_client()
            client.describe_instances(MaxResults=5)
            return {'success': True, 'message': 'Connected to AWS successfully'}
        except Exception as e:
            return {'success': False, 'message': str(e)}
