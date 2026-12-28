import boto3
from pathlib import Path

s3 = boto3.client("s3")

for file in Path("data/olist").glob("*.csv"):
    s3.upload_file(str(file), "olist-raw-bhasker-2026", f"raw/olist/{file.name}")
    print("uploaded", file.name)