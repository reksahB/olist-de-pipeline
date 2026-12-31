"""
upload_one.py - the first simple practice version.
Sends every CSV in data/olist to S3 with no checks and no date folder.
run_ingestion.py replaced it, so you don't need to run this one.

    find CSV files -> send each one to S3
"""
# boto3: Amazon's Python tool for talking to AWS
import boto3
# Path: handles folder and file paths
from pathlib import Path

# Connect to S3 with the default AWS keys saved on your laptop
s3 = boto3.client("s3")

# glob("*.csv") finds every file ending in .csv. Take them one at a time.
for file in Path("data/olist").glob("*.csv"):
    # Send it: (file on laptop, bucket name, path inside the bucket)
    s3.upload_file(str(file), "olist-raw-bhasker-2026", f"raw/olist/{file.name}")
    # Say which file was sent
    print("uploaded", file.name)
