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
        self.versioning_config = None
        self.lifecycle = None

    def create(self):
        """Create the S3 bucket."""
        self.bucket = s3.Bucket(
            self.name,
            bucket=self.name,
            tags={"Name": self.name, "Environment": pulumi.get_stack()}
        )

        # Enable versioning if requested
        if self.versioning:
            self.versioning_config = s3.BucketVersioning(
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

    def add_noncurrent_expiration(self, noncurrent_days: int = 30, abort_multipart_days: int = 7):
        """Expire old versions, leftover delete markers and abandoned multipart uploads.

        Meant for versioned buckets: a deleted or overwritten object stays as a noncurrent
        version for noncurrent_days, so a client allowed to delete objects cannot destroy
        them right away.
        """
        self.lifecycle = s3.BucketLifecycleConfiguration(
            f"{self.name}-lifecycle",
            bucket=self.bucket.id,
            rules=[s3.BucketLifecycleConfigurationRuleArgs(
                id="expire-noncurrent-versions",
                status="Enabled",
                filter=s3.BucketLifecycleConfigurationRuleFilterArgs(prefix=""),
                noncurrent_version_expiration=s3.BucketLifecycleConfigurationRuleNoncurrentVersionExpirationArgs(
                    noncurrent_days=noncurrent_days,
                ),
                expiration=s3.BucketLifecycleConfigurationRuleExpirationArgs(
                    expired_object_delete_marker=True,
                ),
                abort_incomplete_multipart_upload=s3.BucketLifecycleConfigurationRuleAbortIncompleteMultipartUploadArgs(
                    days_after_initiation=abort_multipart_days,
                ),
            )],
            opts=pulumi.ResourceOptions(
                depends_on=[self.versioning_config] if self.versioning_config else None,
            ),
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