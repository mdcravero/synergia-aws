"""Minimal AWS Infrastructure for Home Lab with Pulumi"""

import pulumi
from infrastructure.networking.vpc import VPC
from infrastructure.compute.ec2 import EC2Instance
from infrastructure.storage.s3 import S3Bucket
from infrastructure.security.security_groups import WebSecurityGroup
from infrastructure.security.iam import AuthentikBackupUser
from config.settings import Config, get_env_config

# Initialize configuration
config = Config()
env_config = get_env_config()

# Conditionally create VPC
vpc = None
web_sg = None
if env_config.get("enable_vpc", True):
    vpc = VPC(f"{config.project_name}-k8s").create()
    # Create security group only if VPC exists
    if env_config.get("enable_security_group", True):
        web_sg = WebSecurityGroup(f"{config.project_name}-web-sg-k8s", vpc.vpc.id).create()

# Conditionally create resources based on configuration
outputs = {}

# Create S3 bucket if enabled
if env_config.get("enable_s3", None):
    bucket = S3Bucket(f"{config.project_name}-bucket-k8s").create()
    outputs['bucket_name'] = bucket.bucket.id

# Create Authentik backup bucket and user if enabled
if env_config.get("enable_authentik_backup", True):
    # Create the backup bucket
    backup_bucket = S3Bucket("synergia-authentik-bkp", versioning=False).create()
    outputs['authentik_backup_bucket'] = backup_bucket.bucket.id

    # Create IAM user with limited permissions
    backup_user = AuthentikBackupUser("synergia-authentik-bkp").create()
    outputs['authentik_backup_user'] = backup_user.user.name
    outputs['authentik_backup_access_key_id'] = backup_user.user.access_key.id
    outputs['authentik_backup_secret_access_key'] = backup_user.user.access_key.secret
    # Debug: output policy information
    if backup_user.policy:
        outputs['authentik_backup_policy_name'] = backup_user.policy.name

# Create EC2 instance if enabled
if env_config.get("enable_ec2", True):
    if vpc is None:
        raise ValueError("EC2 instance requires VPC to be enabled")
    ec2_instance = EC2Instance(
        f"{config.project_name}-web-k8s",
        instance_type=env_config["instance_type"]
    )
    if web_sg:
        ec2_instance.add_security_group(web_sg.security_group)
    ec2_instance.create(subnet_id=vpc.subnets[0].id)  # Use first public subnet
    outputs.update({
        'instance_id': ec2_instance.instance.id,
        'instance_public_ip': ec2_instance.instance.public_ip,
    })

# Export VPC ID only if VPC was created
if vpc:
    outputs['vpc_id'] = vpc.vpc.id

# Export all outputs
for key, value in outputs.items():
    pulumi.export(key, value)
