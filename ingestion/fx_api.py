"""
fx_api.py - the exchange-rate collector.
Asks the Frankfurter API for daily BRL to USD and INR rates, one month
at a time, and saves each month as a JSON file in S3 under raw/fx/.
It remembers the last date it saved, so a rerun fetches only new months.

Reads:     the API, config/sources.yml, and the watermark in S3
Produces:  one JSON file per month in raw/fx/
Uses:      make_s3_client from upload.py

    read watermark -> list missing months -> ask API -> save month -> move watermark

API       = a web address that returns data instead of a page.
WATERMARK = a bookmark. It holds the last date loaded, so we know where to continue.
"""
# argparse: reads options typed in the terminal, such as --to 2017-12-31
import argparse
# json: converts between Python data and JSON text
import json
# time: lets the code pause
import time
# date = a calendar day. timedelta = a length of time, such as 4 days
from datetime import date, timedelta
# Path: handles folder and file paths
from pathlib import Path

# requests: calls web addresses
import requests
# yaml: reads .yml settings files
import yaml

# Borrow the Day 2 function that connects to S3
from upload import make_s3_client

# The folder this file sits in (ingestion)
HERE = Path(__file__).parent
# The API's address
API_URL = "https://api.frankfurter.dev/v2/rates"
# Where the bookmark file sits in the bucket
WATERMARK_KEY = "state/fx_watermark.json"
# Where the very first run starts
FIRST_DATE = date(2016, 9, 1)  # Olist's first orders are from September 2016
# How many times to try each month before giving up
MAX_ATTEMPTS = 4
# Seconds to wait before the 2nd attempt. The wait doubles each time after that.
FIRST_WAIT = 15
# Seconds to pause between months, so we don't call the API too fast
PAUSE_BETWEEN_MONTHS = 5


# 1. Cut a long date range into months: a list of (first day, last day) pairs
#    Example: 15 Jan to 10 Mar -> (15 Jan, 31 Jan), (1 Feb, 28 Feb), (1 Mar, 10 Mar)
def split_into_months(start: date, end: date) -> list[tuple[date, date]]:
    # Start with an empty list
    months = []
    # Put a finger on the first day
    current = start
    # Repeat until the finger passes the end date
    while current <= end:
        # Day 28 plus 4 days always lands in the next month.
        # .replace(day=1) then moves back to the 1st of that month.
        next_month = (current.replace(day=28) + timedelta(days=4)).replace(day=1)
        # One day before the 1st is the last day of this month.
        # min() picks the earlier date, so we never go past the end.
        last_day = min(next_month - timedelta(days=1), end)
        # Add this pair to the list
        months.append((current, last_day))
        # Move the finger to the first day of the next month
        current = last_day + timedelta(days=1)
    # Give back the finished list
    return months


# 2. Ask the API for one month of rates, trying again if the problem is temporary
def fetch_rates(start: date, end: date) -> list[dict]:
    # The part after "?" in the web link. isoformat() writes a date as 2017-01-31
    params = {
        "from": start.isoformat(),
        "to": end.isoformat(),
        "base": "BRL",
        "quotes": "USD,INR",
    }
    # Count 1, 2, 3, 4. range() stops before its last number, so we add 1.
    for attempt in range(1, MAX_ATTEMPTS + 1):
        # TRY BLOCK = "try this, and if it goes wrong, do that instead".
        # Like phoning a shop: if the line drops, you call again.
        try:
            # Call the API. Give up if it stays silent for 30 seconds.
            reply = requests.get(API_URL, params=params, timeout=30)
            # status_code is the result number. 200 means OK.
            # 429 = too many requests, 500 and above = the API's own problem
            # So this line means "it is NOT a temporary problem"
            if reply.status_code != 429 and reply.status_code < 500:
                # Stop with an error for codes such as 404 (wrong address).
                # Trying again would not help. For 200 it does nothing.
                reply.raise_for_status()
                # Turn the reply into a Python list and leave the function
                return reply.json()
            # We only get here for a temporary problem. Remember what it was.
            problem = f"HTTP {reply.status_code}"
        # We come here if the connection dropped or took too long
        except (requests.ConnectionError, requests.Timeout) as error:
            problem = error
        # Show which attempt failed and why
        print(f"Attempt {attempt} of {MAX_ATTEMPTS} failed: {problem}")
        # Wait before trying again, but not after the last attempt
        if attempt < MAX_ATTEMPTS:
            # ** means "to the power of". 2 ** 0 is 1, 2 ** 1 is 2, 2 ** 2 is 4.
            # So we wait 15 x 1, then 15 x 2, then 15 x 4 = 15, 30, 60 seconds.
            # Waiting longer each time is called "exponential backoff".
            wait = FIRST_WAIT * 2 ** (attempt - 1)
            print(f"Waiting {wait} seconds before trying again")
            time.sleep(wait)
    # All 4 attempts failed, so stop the program with a clear message
    raise RuntimeError(f"No reply from the API for {start} to {end}")


# 3. Find the date to start from: the day after the watermark
def read_start_date(s3, bucket: str) -> date:
    try:
        # Fetch the bookmark file from S3
        saved = s3.get_object(Bucket=bucket, Key=WATERMARK_KEY)
        # Read its text, turn it into a dictionary, and pick out last_date
        last_date = json.loads(saved["Body"].read())["last_date"]
        # Turn the text into a date and start one day later
        return date.fromisoformat(last_date) + timedelta(days=1)
    # NoSuchKey = "that file is not in S3"
    except s3.exceptions.NoSuchKey:
        # No bookmark yet, so this is the first run
        return FIRST_DATE


# 4. Turn Python data into JSON text and save it as one file in S3
def save_json(s3, bucket: str, key: str, data) -> None:
    # Key = the file's path in the bucket. Body = what goes inside the file.
    # dumps() makes JSON text. encode() turns text into bytes, which S3 stores.
    # If a file with this name already exists, S3 replaces it.
    s3.put_object(Bucket=bucket, Key=key, Body=json.dumps(data).encode("utf-8"))


# 5. Run the steps in order
def main() -> None:
    # Read the --to date typed in the terminal
    parser = argparse.ArgumentParser()
    # If you don't type --to, use 2018-10-31
    parser.add_argument("--to", default="2018-10-31")
    args = parser.parse_args()
    # Turn that text into a real date
    end = date.fromisoformat(args.to)

    # Read the bucket and profile from the same settings file as Day 2
    with open(HERE / "config" / "sources.yml") as f:
        config = yaml.safe_load(f)
    bucket = config["bucket"]
    # Connect to S3
    s3 = make_s3_client(config["aws_profile"])

    # Work out which months are still missing
    months = split_into_months(read_start_date(s3, bucket), end)
    # An empty list means everything is already loaded
    if not months:
        print("Nothing new to load")

    # Fetch and save each month. Each round takes one (first day, last day) pair.
    for first_day, last_day in months:
        # Get this month's rates from the API
        rates = fetch_rates(first_day, last_day)
        # Stop if the API sent an empty list, so we never bookmark a month with no data
        if not rates:
            raise RuntimeError(f"The API sent no rates for {first_day} to {last_day}")
        # Build the file name, e.g. raw/fx/fx_2017-01-01_to_2017-01-31.json
        key = f"raw/fx/fx_{first_day}_to_{last_day}.json"
        # Save the rates first...
        save_json(s3, bucket, key, rates)
        # ...and move the watermark only after the month is safely in S3
        save_json(s3, bucket, WATERMARK_KEY, {"last_date": last_day.isoformat()})
        # len(rates) counts the records
        print(f"SAVED  s3://{bucket}/{key}  ({len(rates)} rates)")
        # Pause before the next month, so the API doesn't block us (HTTP 429)
        time.sleep(PAUSE_BETWEEN_MONTHS)


# Run main() only when you run this file directly.
# A test can then import this file without starting a real load.
if __name__ == "__main__":
    main()
