"""
run_ingestion.py - the boss. Run this one file.
Reads config/sources.yml, asks validate.py to check all 9 files,
then asks upload.py to send them to S3.
"""
import sys
from pathlib import Path
import yaml
from validate import validate_all
from upload import make_s3_client, upload_all

HERE = Path(__file__).parent

# 1. Read the settings list
with open(HERE / "config" / "sources.yml") as f:
    config = yaml.safe_load(f)

# 2. Check every file on the list
download_dir = (HERE / config["download_dir"]).resolve()
ok = validate_all(download_dir, config["sources"])

# 3. Upload only if every file passed
if ok:
    print("All files passed, uploading...")
    s3 = make_s3_client(config["aws_profile"])
    upload_all(s3, config["bucket"], download_dir, config["sources"])
    print("Done: all files uploaded")
else:
    print("Some files failed, fix before uploading")
    # Tell the computer this run failed (0 = success, 1 = failure)
    sys.exit(1)