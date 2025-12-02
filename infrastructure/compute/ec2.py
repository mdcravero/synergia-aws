"""EC2 instance management."""

import pulumi
from pulumi_aws import ec2


class EC2Instance:
    """Manages EC2 instances with configurable options."""

    def __init__(self, name: str, instance_type: str = "t3.micro", ami_id: str = None):
        self.name = name
        self.instance_type = instance_type
        self.ami_id = ami_id or self._get_default_ami()
        self.instance = None
        self.security_groups = []

    def _get_default_ami(self) -> str:
        """Get default AMI ID for the current region."""
        # This would typically use a data source to get the latest AMI
        # For now, using a placeholder - in production, use aws.ec2.get_ami()
        return "ami-0c55b159cbfafe1d0"  # Amazon Linux 2 in us-east-1

    def add_security_group(self, security_group):
        """Add a security group to the instance."""
        self.security_groups.append(security_group)

    def create(self, subnet_id: str = None, key_name: str = None):
        """Create the EC2 instance."""
        self.instance = ec2.Instance(
            self.name,
            instance_type=self.instance_type,
            ami=self.ami_id,
            subnet_id=subnet_id,
            key_name=key_name,
            vpc_security_group_ids=[sg.id for sg in self.security_groups] if self.security_groups else None,
            tags={"Name": self.name}
        )
        return self


class AutoScalingGroup:
    """Manages Auto Scaling Groups for EC2 instances."""

    def __init__(self, name: str, launch_template_name: str, min_size: int = 1, max_size: int = 3, desired_capacity: int = 1):
        self.name = name
        self.launch_template_name = launch_template_name
        self.min_size = min_size
        self.max_size = max_size
        self.desired_capacity = desired_capacity
        self.asg = None

    def create(self, subnet_ids: list, target_group_arns: list = None):
        """Create the Auto Scaling Group."""
        self.asg = ec2.Group(
            self.name,
            launch_template=ec2.GroupLaunchTemplateArgs(
                name=self.launch_template_name,
                version="$Latest",
            ),
            min_size=self.min_size,
            max_size=self.max_size,
            desired_capacity=self.desired_capacity,
            vpc_zone_identifiers=subnet_ids,
            target_group_arns=target_group_arns or [],
            tags=[ec2.GroupTagArgs(
                key="Name",
                value=self.name,
                propagate_at_launch=True,
            )]
        )
        return self