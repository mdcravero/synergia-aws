"""S3 bucket management."""

import pulumi
from pulumi_aws import s3


class S3Bucket:
    """Manages S3 buckets with configurable options."""

    def __init__(self, name: str, versioning: bool = False, encryption: bool = True):
        self.name = name
        self.versioning = versioning
        self.encryption = encryption
        self.bucket = None
        self.bucket_policy = None

    def create(self):
        """Create the S3 bucket."""
        self.bucket = s3.Bucket(
            self.name,
            bucket=self.name,
            tags={"Name": self.name, "Environment": pulumi.get_stack()}
        )

        # Enable versioning if requested
        if self.versioning:
            s3.BucketVersioning(
                f"{self.name}-versioning",
                bucket=self.bucket.id,
                versioning_configuration=s3.BucketVersioningVersioningConfigurationArgs(
                    status="Enabled",
                ),
            )

        # Enable server-side encryption if requested
        if self.encryption:
            s3.BucketServerSideEncryptionConfiguration(
                f"{self.name}-encryption",
                bucket=self.bucket.id,
                rules=[s3.BucketServerSideEncryptionConfigurationRuleArgs(
                    apply_server_side_encryption_by_default=s3.BucketServerSideEncryptionConfigurationRuleApplyServerSideEncryptionByDefaultArgs(
                        sse_algorithm="AES256",
                    ),
                )],
            )

        # Block public access by default
        s3.BucketPublicAccessBlock(
            f"{self.name}-public-access-block",
            bucket=self.bucket.id,
            block_public_acls=True,
            block_public_policy=True,
            ignore_public_acls=True,
            restrict_public_buckets=True,
        )

        return self

    def add_bucket_policy(self, policy_document: str):
        """Add a bucket policy."""
        self.bucket_policy = s3.BucketPolicy(
            f"{self.name}-policy",
            bucket=self.bucket.id,
            policy=policy_document,
        )
        return self