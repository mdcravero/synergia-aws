"""Security group management."""

import pulumi
from pulumi_aws import ec2


class SecurityGroup:
    """Manages security groups with predefined rules."""

    def __init__(self, name: str, description: str = "", vpc_id: str = None):
        self.name = name
        self.description = description or f"Security group for {name}"
        self.vpc_id = vpc_id
        self.security_group = None

    def create(self):
        """Create the security group."""
        self.security_group = ec2.SecurityGroup(
            self.name,
            name=self.name,
            description=self.description,
            vpc_id=self.vpc_id,
            tags={"Name": self.name}
        )
        return self

    def add_ingress_rule(self, from_port: int, to_port: int, protocol: str, cidr_blocks: list = None, security_groups: list = None, description: str = ""):
        """Add an ingress rule."""
        ec2.SecurityGroupRule(
            f"{self.name}-ingress-{from_port}-{to_port}",
            type="ingress",
            from_port=from_port,
            to_port=to_port,
            protocol=protocol,
            cidr_blocks=cidr_blocks,
            security_group_id=self.security_group.id,
            description=description,
        )

    def add_egress_rule(self, from_port: int, to_port: int, protocol: str, cidr_blocks: list = None, description: str = ""):
        """Add an egress rule."""
        ec2.SecurityGroupRule(
            f"{self.name}-egress-{from_port}-{to_port}",
            type="egress",
            from_port=from_port,
            to_port=to_port,
            protocol=protocol,
            cidr_blocks=cidr_blocks,
            security_group_id=self.security_group.id,
            description=description,
        )


class WebSecurityGroup(SecurityGroup):
    """Security group for web servers."""

    def __init__(self, name: str, vpc_id: str):
        super().__init__(name, f"Security group for web servers - {name}", vpc_id)

    def create(self):
        """Create security group with web server rules."""
        super().create()

        # Allow HTTP
        self.add_ingress_rule(80, 80, "tcp", ["0.0.0.0/0"], description="Allow HTTP")
        # Allow HTTPS
        self.add_ingress_rule(443, 443, "tcp", ["0.0.0.0/0"], description="Allow HTTPS")
        # Allow SSH (restrict to specific IPs in production)
        self.add_ingress_rule(22, 22, "tcp", ["0.0.0.0/0"], description="Allow SSH")

        # Allow all outbound
        self.add_egress_rule(0, 0, "-1", ["0.0.0.0/0"], description="Allow all outbound")

        return self