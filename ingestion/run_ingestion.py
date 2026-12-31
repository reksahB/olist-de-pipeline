"""
run_ingestion.py - the boss. Run this one file.
Reads config/sources.yml, asks validate.py to check all 9 files,
then asks upload.py to send them to S3.

Reads:     config/sources.yml
Produces:  9 files in S3, or an error if any check fails
Uses:      validate.py and upload.py

    read settings -> check all files -> all good? -> upload
                                     -> a problem? -> stop with code 1
"""
# sys: lets the program tell the computer whether it worked or failed
import sys
# Path: handles folder and file paths
from pathlib import Path
# yaml: reads .yml settings files
import yaml
# Borrow functions from the other two files in this folder
from validate import validate_all
from upload import make_s3_client, upload_all

# __file__ is this file. ".parent" is the folder it sits in (ingestion).
HERE = Path(__file__).parent

# 1. Read the settings list
# Open the file, call it f, and close it automatically afterwards
with open(HERE / "config" / "sources.yml") as f:
    # Turn the settings text into a Python dictionary
    config = yaml.safe_load(f)

# 2. Check every file on the list
# Build the full path to data/olist. ".resolve()" tidies up the "../" part.
download_dir = (HERE / config["download_dir"]).resolve()
# ok is True if every file passed, or False if any failed
ok = validate_all(download_dir, config["sources"])

# 3. Upload only if every file passed
if ok:
    print("All files passed, uploading...")
    # Connect to S3 using the saved AWS profile
    s3 = make_s3_client(config["aws_profile"])
    # Send all 9 files
    upload_all(s3, config["bucket"], download_dir, config["sources"])
    print("Done: all files uploaded")
else:
    print("Some files failed, fix before uploading")
    # Tell the computer this run failed (0 = success, 1 = failure)
    # On Day 9, Airflow uses this number to know that the step failed.
    sys.exit(1)
