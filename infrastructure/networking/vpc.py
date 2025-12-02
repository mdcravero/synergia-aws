"""VPC and networking resources."""

import pulumi
from pulumi_aws import ec2


class VPC:
    """Manages VPC and related networking resources."""

    def __init__(self, name: str, cidr_block: str = "10.0.0.0/16"):
        self.name = name
        self.cidr_block = cidr_block
        self.vpc = None
        self.subnets = []
        self.internet_gateway = None
        self.route_table = None

    def create(self):
        """Create VPC infrastructure."""
        # Create VPC
        self.vpc = ec2.Vpc(
            f"{self.name}-vpc",
            cidr_block=self.cidr_block,
            enable_dns_hostnames=True,
            enable_dns_support=True,
            tags={"Name": f"{self.name}-vpc"}
        )

        # Create Internet Gateway
        self.internet_gateway = ec2.InternetGateway(
            f"{self.name}-igw",
            vpc_id=self.vpc.id,
            tags={"Name": f"{self.name}-igw"}
        )

        # Create subnets (public and private)
        self._create_subnets()

        # Create route table
        self.route_table = ec2.RouteTable(
            f"{self.name}-rt",
            vpc_id=self.vpc.id,
            routes=[
                ec2.RouteTableRouteArgs(
                    cidr_block="0.0.0.0/0",
                    gateway_id=self.internet_gateway.id,
                )
            ],
            tags={"Name": f"{self.name}-rt"}
        )

        return self

    def _create_subnets(self):
        """Create public and private subnets."""
        # Get AWS region from config
        region = pulumi.Config('aws').get('region') or 'us-east-1'

        # Public subnets
        for i, az in enumerate(["a", "b", "c"]):
            subnet = ec2.Subnet(
                f"{self.name}-public-subnet-{az}",
                vpc_id=self.vpc.id,
                cidr_block=f"10.0.{i*10}.0/24",
                availability_zone=f"{region}{az}",
                map_public_ip_on_launch=True,
                tags={"Name": f"{self.name}-public-subnet-{az}", "Type": "public"}
            )
            self.subnets.append(subnet)

        # Private subnets
        for i, az in enumerate(["a", "b", "c"]):
            subnet = ec2.Subnet(
                f"{self.name}-private-subnet-{az}",
                vpc_id=self.vpc.id,
                cidr_block=f"10.0.{100+i*10}.0/24",
                availability_zone=f"{region}{az}",
                tags={"Name": f"{self.name}-private-subnet-{az}", "Type": "private"}
            )
            self.subnets.append(subnet)