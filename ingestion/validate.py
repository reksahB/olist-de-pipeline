"""
validate.py - the inspector.
Opens each Olist CSV and checks that its required columns
(listed in config/sources.yml) are present before uploading.

Reads:     the CSV files in data/olist
Produces:  True if every file is good, False if any file has a problem
Used by:   run_ingestion.py

    file list -> file exists? -> read header -> any column missing? -> True / False
"""
# csv: Python's tool for reading CSV files
import csv
# Path: handles folder and file paths
from pathlib import Path


# FUNCTION = a named set of steps you can reuse, like a recipe.
# "def" creates it. The names in brackets are what you must give it.
# "csv_path: Path" is a hint: csv_path should be a file path.
# "-> list[str]" is a hint: it gives back a list of text values.
def check_columns(csv_path: Path, required_columns: list[str]) -> list[str]:
    """Return the required columns missing from the CSV header."""
    # Open the file and call it f. "with" closes it for us at the end.
    # newline="" lets the csv tool handle line endings by itself.
    # utf-8-sig reads accents, and skips a hidden mark some files start with.
    with open(csv_path, newline="", encoding="utf-8-sig") as f:
        # csv.reader(f) splits each line into columns.
        # next(...) takes only the first line, which is the header.
        header = next(csv.reader(f))
    # Go through the required columns and keep only those NOT in the header.
    # An empty list means nothing is missing. This short form is called a
    # "list comprehension": a for loop that builds a list in one line.
    return [col for col in required_columns if col not in header]


# This function checks every file on the list.
# "-> bool" is a hint: it gives back True or False.
def validate_all(download_dir: Path, sources: list[dict]) -> bool:
    # Start by assuming everything is fine
    all_ok = True
    # Take one source at a time. src is a dictionary with name, file, required_columns
    for src in sources:
        # Join folder + file name, for example data/olist + olist_orders_dataset.csv
        path = download_dir / src["file"]
        # If the file is not in the folder...
        if not path.exists():
            # ...say which one is missing (an f-string puts values inside text)
            print(f"MISSING FILE  {src['name']}: {path}")
            # Remember that something went wrong
            all_ok = False
            # "continue" = skip the rest of this round and go to the next file
            continue
        # The file exists, so ask the function above which columns are missing
        missing = check_columns(path, src["required_columns"])
        # A list with something in it counts as True, so this means "some are missing"
        if missing:
            print(f"BAD COLUMNS   {src['name']}: missing {missing}")
            all_ok = False
        # Otherwise the list was empty and the file is good
        else:
            print(f"OK            {src['name']}")
    # Give back the final answer after checking all files
    return all_ok
