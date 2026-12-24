# Synergia AWS Infrastructure

A minimal, modular AWS infrastructure deployment for home lab using Pulumi and Python with conditional resource creation.

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                 Home Lab Infrastructure                     │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │
│  │  Networking │  │   Compute   │  │   Storage   │         │
│  │   - VPC     │  │   - EC2     │  │   - S3      │         │
│  │   - Subnets │  │             │  │             │         │
│  │   - IGW     │  │             │  │             │         │
│  └─────────────┘  └─────────────┘  └─────────────┘         │
│                                                             │
│  ┌─────────────┐  ┌─────────────┐                           │
│  │  Security   │  │  Config     │                           │
│  │   - SG      │  │   - Stack   │                           │
│  │             │  │   - Flags   │                           │
│  │             │  │   - Tags    │                           │
│  └─────────────┘  └─────────────┘                           │
└─────────────────────────────────────────────────────────────┘
```

## Project Structure

```
synergia-aws/
├── infrastructure/          # Modular infrastructure components
│   ├── networking/         # VPC, subnets, gateways
│   ├── compute/            # EC2 instances
│   ├── storage/            # S3 buckets
│   └── security/           # Security groups
├── config/                 # Configuration management
│   └── settings.py         # Home lab configuration
├── Pulumi.yaml            # Project configuration
├── Pulumi.k8s.yaml        # Single stack config for home lab
├── __main__.py            # Main deployment script
└── requirements.txt       # Python dependencies
```

## Stack

- **k8s**: Single stack for home lab with conditional resource deployment

## Quick Start

### Prerequisites

- Python 3.9+
- AWS CLI configured
- Pulumi CLI installed

### Setup

1. **Navigate to the project:**
   ```bash
   cd synergia-aws
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment:**
   ```bash
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

4. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Initialize the k8s stack:**
   ```bash
   pulumi stack init k8s
   ```

4. **Configure AWS region:**
   ```bash
   pulumi config set aws:region us-east-1
   ```

5. **Deploy to k8s stack:**
   ```bash
   pulumi up --stack k8s
   ```

### Stack Management

```bash
# Select the k8s stack
pulumi stack select k8s

# View stack outputs
pulumi stack output

# Destroy resources
pulumi destroy --stack k8s

# Preview changes
pulumi preview --stack k8s
```

## Configuration

### Conditional Resource Deployment

Control which resources are created using configuration flags in `Pulumi.k8s.yaml`:

```yaml
config:
  aws:region: us-east-1
  synergia-aws:instance_type: t3.micro
  synergia-aws:enable_vpc: "true"           # Enable/disable VPC and networking
  synergia-aws:enable_security_group: "true" # Enable/disable security groups
  synergia-aws:enable_s3: "true"            # Enable/disable S3 bucket
  synergia-aws:enable_ec2: "false"          # Enable/disable EC2 instance
```

### Configuration Options

- **enable_vpc**: Creates VPC, subnets, internet gateway, and route tables
- **enable_security_group**: Creates security groups (requires VPC)
- **enable_s3**: Creates S3 bucket with encryption and public access blocking
- **enable_ec2**: Creates EC2 instance (requires VPC and security group)
- **enable_authentik_backup**: Creates the `synergia-authentik-bkp` bucket and its IAM user
- **enable_offsite_backup**: Creates the versioned `synergia-offsite-bkp` bucket (noncurrent versions expire after 30 days) and an IAM user limited to it, for restic on the Proxmox host. Read the key with `pulumi stack output offsite_backup_secret_access_key --show-secrets`
- **instance_type**: EC2 instance type (default: t3.micro)

### Examples

**Deploy only S3 storage:**
```yaml
synergia-aws:enable_vpc: "false"
synergia-aws:enable_s3: "true"
synergia-aws:enable_ec2: "false"
```

**Deploy networking + EC2:**
```yaml
synergia-aws:enable_vpc: "true"
synergia-aws:enable_s3: "false"
synergia-aws:enable_ec2: "true"
```

## Adding New Components

1. Create a new module in the appropriate `infrastructure/` subdirectory
2. Implement your resource class with a `create()` method
3. Add conditional logic in `__main__.py` based on config flags
4. Add configuration options to `config/settings.py`

## Security Best Practices

- All S3 buckets have public access blocked by default
- Security groups follow least-privilege principle
- Resources are tagged for cost tracking and management
- Configuration supports conditional deployment for minimal exposure


## Contributing

1. Create a feature branch
2. Make changes following the modular structure
3. Test with `pulumi preview --stack k8s`
4. Submit a pull request

## Cost Optimization

- Use conditional deployment to create only needed resources
- Start with minimal instance types (t3.micro)
- Clean up unused resources regularly
- Monitor costs with AWS Cost Explorer