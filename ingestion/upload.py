"""
upload.py - the delivery person.
Sends each Olist CSV to S3 into raw/olist/<name>/ingest_date=<today>/,
retrying up to 5 times if the network drops.

Reads:     the CSV files in data/olist
Produces:  the same files in your S3 bucket
Used by:   run_ingestion.py and fx_api.py (which borrows make_s3_client)

    connect to S3 -> build the S3 path -> send file -> next file
"""
# date: a calendar day, used here to get today's date
from datetime import date
# Path: handles folder and file paths
from pathlib import Path

# boto3: Amazon's Python tool for talking to AWS
import boto3
# Config: extra settings for the AWS connection, such as retries
from botocore.config import Config


# This function connects to S3 and gives back the connection.
# "profile" is the name of the AWS keys saved on your laptop ("default").
def make_s3_client(profile: str):
    # retries: try each upload up to 5 times if the network fails
    # Session = "log in using this saved profile". No keys are written in the code.
    session = boto3.Session(profile_name=profile)
    # Give back a client, which is like a phone line to S3
    return session.client("s3", config=Config(retries={"max_attempts": 5, "mode": "standard"}))


# This function uploads every file on the list.
# "-> None" is a hint: it does a job but gives nothing back.
def upload_all(s3, bucket: str, download_dir: Path, sources: list[dict]) -> None:
    # Today's date written as text
    today = date.today().isoformat()  # e.g. 2026-12-30
    # Take one source at a time
    for src in sources:
        # Where the file is on your laptop
        local_file = download_dir / src["file"]
        # Where it goes in S3. The date is in the path, so running again on the
        # same day overwrites the file instead of making a duplicate.
        s3_key = f"raw/olist/{src['name']}/ingest_date={today}/{src['file']}"
        # Send it: (file on laptop, bucket name, path inside the bucket)
        s3.upload_file(str(local_file), bucket, s3_key)
        # Say that it worked
        print(f"UPLOADED  s3://{bucket}/{s3_key}")
