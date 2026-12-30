"""
upload.py - the delivery person.
Sends each Olist CSV to S3 into raw/olist/<name>/ingest_date=<today>/,
retrying up to 5 times if the network drops.
"""
from datetime import date
from pathlib import Path

import boto3
from botocore.config import Config


def make_s3_client(profile: str):
    # retries: try each upload up to 5 times if the network fails
    session = boto3.Session(profile_name=profile)
    return session.client("s3", config=Config(retries={"max_attempts": 5, "mode": "standard"}))


def upload_all(s3, bucket: str, download_dir: Path, sources: list[dict]) -> None:
    today = date.today().isoformat()  # e.g. 2026-12-30
    for src in sources:
        local_file = download_dir / src["file"]
        s3_key = f"raw/olist/{src['name']}/ingest_date={today}/{src['file']}"
        s3.upload_file(str(local_file), bucket, s3_key)
        print(f"UPLOADED  s3://{bucket}/{s3_key}")