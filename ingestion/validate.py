"""
validate.py - the inspector.
Opens each Olist CSV and checks that its required columns
(listed in config/sources.yml) are present before uploading.
"""
import csv
from pathlib import Path


def check_columns(csv_path: Path, required_columns: list[str]) -> list[str]:
    """Return the required columns missing from the CSV header."""
    with open(csv_path, newline="", encoding="utf-8-sig") as f:
        header = next(csv.reader(f))
    return [col for col in required_columns if col not in header]


def validate_all(download_dir: Path, sources: list[dict]) -> bool:
    all_ok = True
    for src in sources:
        path = download_dir / src["file"]
        if not path.exists():
            print(f"MISSING FILE  {src['name']}: {path}")
            all_ok = False
            continue
        missing = check_columns(path, src["required_columns"])
        if missing:
            print(f"BAD COLUMNS   {src['name']}: missing {missing}")
            all_ok = False
        else:
            print(f"OK            {src['name']}")
    return all_ok