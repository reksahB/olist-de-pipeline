"""
reviews_to_json.py - the repacker.
Takes the one big reviews CSV and writes it again as JSON files,
one file per month. This gives us a second kind of data (JSON documents)
to load on Day 4 with Snowpipe, Snowflake's automatic loader.

Reads:     config/sources.yml and the reviews CSV in data/olist
Produces:  files such as data/reviews/reviews_2017-05.json
Runs:      only on your laptop. It does not touch S3.

    read CSV -> put each review in its month's pile -> write one file per pile

JSON LINES = a file where every line is one complete JSON record.
Example line:  {"review_id": "abc", "review_score": "5"}
"""
# csv: reads CSV files
import csv
# json: converts Python data into JSON text
import json
# defaultdict: a dictionary that creates an empty value for a new key by itself
from collections import defaultdict
# Path: handles folder and file paths
from pathlib import Path

# yaml: reads .yml settings files
import yaml

# The folder this file sits in (ingestion)
HERE = Path(__file__).parent


# 1. Read the CSV and sort the reviews into piles, one pile per month
#    Like sorting letters into 12 trays by the month on the stamp.
def group_by_month(csv_path: Path) -> dict[str, list[dict]]:
    # Every new month starts with an empty list, so we never have to create it
    piles = defaultdict(list)
    # Open the file and call it f. "with" closes it for us at the end.
    # newline="" matters here: some comments contain line breaks inside quotes.
    with open(csv_path, newline="", encoding="utf-8-sig") as f:
        # DictReader turns each row into a dictionary: {column name: value}
        for row in csv.DictReader(f):
            # The date looks like 2017-05-13 00:00:00.
            # [:7] takes the first 7 characters, which gives 2017-05
            month = row["review_creation_date"][:7]
            # Put this review in its month's pile
            piles[month].append(row)
    # Give back all the piles
    return piles


# 2. Write each pile to its own file
def write_json_files(piles: dict[str, list[dict]], out_dir: Path) -> None:
    # Create the folder. No error if it is already there.
    out_dir.mkdir(parents=True, exist_ok=True)
    # Take one month at a time, oldest first. .items() gives (month, its reviews)
    for month, reviews in sorted(piles.items()):
        # Build the file name, e.g. reviews_2017-05.json
        out_file = out_dir / f"reviews_{month}.json"
        # "w" means write. If the file exists, it is replaced, so reruns are safe.
        with open(out_file, "w", encoding="utf-8", newline="\n") as f:
            for review in reviews:
                # dumps() makes JSON text. ensure_ascii=False keeps Portuguese
                # letters such as "ã" readable. "\n" ends the line.
                f.write(json.dumps(review, ensure_ascii=False) + "\n")
        # len(reviews) counts the reviews in this pile
        print(f"WROTE  {out_file.name}  ({len(reviews)} reviews)")


# 3. Run the steps in order
def main() -> None:
    # Read the same settings file as before
    with open(HERE / "config" / "sources.yml") as f:
        config = yaml.safe_load(f)
    # Full path to data/olist. ".resolve()" tidies up the "../" part.
    download_dir = (HERE / config["download_dir"]).resolve()
    # Go through the sources and take the file name of the one called "reviews"
    file_name = next(s["file"] for s in config["sources"] if s["name"] == "reviews")

    # Sort the reviews into months
    piles = group_by_month(download_dir / file_name)
    # Write to data/reviews, next to data/olist. Git ignores the data folder.
    write_json_files(piles, download_dir.parent / "reviews")
    # Add up the size of every pile, to compare with the number of rows in the CSV
    total = sum(len(reviews) for reviews in piles.values())
    print(f"Done: {total} reviews in {len(piles)} files")


# Run main() only when you run this file directly
if __name__ == "__main__":
    main()