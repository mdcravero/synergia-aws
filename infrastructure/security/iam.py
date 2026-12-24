"""IAM users, roles, and policies."""

import json
import pulumi
from pulumi_aws import iam


class IAMUser:
    """Manages IAM users with access keys and policies."""

    def __init__(self, name: str, policy_document: str = None):
        self.name = name
        self.policy_document = policy_document
        self.user = None
        self.access_key = None
        self.user_policy = None

    def create(self):
        """Create the IAM user."""
        self.user = iam.User(
            self.name,
            name=self.name,
            tags={"Name": self.name}
        )

        # Create access key
        self.access_key = iam.AccessKey(
            f"{self.name}-key",
            user=self.user.name,
        )

        # Attach policy if provided
        if self.policy_document:
            self.user_policy = iam.UserPolicy(
                f"{self.name}-policy",
                user=self.user.name,
                policy=self.policy_document,
            )

        return self


class S3BackupPolicy:
    """Creates a policy for S3 backup operations."""

    @staticmethod
    def create_backup_policy(bucket_name: str) -> str:
        """Create a policy document for S3 backup operations."""
        return json.dumps({
            "Version": "2012-10-17",
            "Statement": [
                {
                    "Effect": "Allow",
                    "Action": [
                        "s3:PutObject",
                        "s3:GetObject",
                        "s3:DeleteObject",
                        "s3:ListBucket"
                    ],
                    "Resource": [
                        f"arn:aws:s3:::{bucket_name}",
                        f"arn:aws:s3:::{bucket_name}/*"
                    ]
                }
            ]
        })


    @staticmethod
    def create_restic_policy(bucket_name: str) -> str:
        """Create a policy document for a restic repository on a versioned bucket.

        No s3:DeleteObjectVersion and no bucket-level writes: a leaked key can hide
        objects behind delete markers, but their versions stay until the bucket's
        lifecycle rule expires them.
        """
        return json.dumps({
            "Version": "2012-10-17",
            "Statement": [
                {
                    "Effect": "Allow",
                    "Action": [
                        "s3:ListBucket",
                        "s3:GetBucketLocation"
                    ],
                    "Resource": f"arn:aws:s3:::{bucket_name}"
                },
                {
                    "Effect": "Allow",
                    "Action": [
                        "s3:GetObject",
                        "s3:PutObject",
                        "s3:DeleteObject"
                    ],
                    "Resource": f"arn:aws:s3:::{bucket_name}/*"
                }
            ]
        })


class AuthentikBackupUser:
    """Creates IAM user specifically for Authentik backups."""

    def __init__(self, bucket_name: str, username: str = "synergia-k8s"):
        self.bucket_name = bucket_name
        self.username = username
        self.user = None
        self.policy = None

    def create(self):
        """Create the Authentik backup user with appropriate permissions."""
        # Create policy document
        policy_doc = S3BackupPolicy.create_backup_policy(self.bucket_name)

        # Create user
        self.user = iam.User(
            self.username,
            name=self.username,
            tags={"Name": self.username}
        )

        # Create access key
        access_key = iam.AccessKey(
            f"{self.username}-key",
            user=self.user.name,
        )

        # Create inline policy attached to user
        self.policy = iam.UserPolicy(
            f"{self.username}-policy",
            user=self.user.name,
            policy=policy_doc,
        )

        # Store access key reference
        self.user.access_key = access_key

        return self