"""Configuration settings for different environments."""

import os
from typing import Dict, Any
import pulumi


class Config:
    """Centralized configuration management."""

    def __init__(self):
        self.stack_name = pulumi.get_stack()
        self.project_name = pulumi.get_project()
        self._config = pulumi.Config()

    @property
    def environment(self) -> str:
        """Get current environment (dev, staging, prod)."""
        return self.stack_name.split('-')[-1] if '-' in self.stack_name else self.stack_name

    @property
    def is_production(self) -> bool:
        """Check if running in production."""
        return self.environment == 'prod'

    @property
    def common_tags(self) -> Dict[str, str]:
        """Common tags for all resources."""
        return {
            "Project": self.project_name,
            "Environment": self.environment,
            "ManagedBy": "Pulumi",
        }

    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value."""
        return self._config.get(key) or default

    def require(self, key: str) -> Any:
        """Get required configuration value."""
        return self._config.require(key)


# Home lab configuration
DEFAULT_CONFIG = {
    "instance_type": "t3.micro",
    "vpc_cidr": "10.0.0.0/16",
    "enable_vpc": True,
    "enable_security_group": True,
    "enable_s3": True,
    "enable_ec2": True,
    # Authentik backup bucket and user
    "enable_authentik_backup": True,
    # Off-site backup bucket and user for restic on the Proxmox host
    "enable_offsite_backup": False,
}


def get_env_config() -> Dict[str, Any]:
    """Get configuration for home lab."""
    config = Config()
    base_config = DEFAULT_CONFIG.copy()

    # Override with stack-specific config if available
    for key in base_config.keys():
        value = config.get(key)
        if value is not None:
            # Convert string booleans to actual booleans
            if isinstance(value, str):
                if value.lower() in ('true', '1', 'yes', 'on'):
                    base_config[key] = True
                elif value.lower() in ('false', '0', 'no', 'off'):
                    base_config[key] = False
                else:
                    base_config[key] = value
            else:
                base_config[key] = value

    return base_config