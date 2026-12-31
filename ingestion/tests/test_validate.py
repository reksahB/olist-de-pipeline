"""
test_validate.py - the practice drill for validate.py.
Makes tiny fake CSV files and checks that the inspector
gives the right answer for good and bad files.

Run it from the ingestion folder with:  python -m pytest

    make a fake file -> run the check -> is the answer what we expect?
"""
# Borrow the two functions we want to test
from validate import check_columns, validate_all

# pytest runs every function whose name starts with "test_".
# tmp_path is an empty temporary folder that pytest gives to each test.
# "assert" means "this must be true". If it isn't, the test fails.


# Test 1: a file with every column should report nothing missing
def test_good_file_has_no_missing_columns(tmp_path):
    # Choose a name for the fake file
    csv_file = tmp_path / "orders.csv"
    # Write a header and one row into it (\n means "new line")
    csv_file.write_text("order_id,customer_id\n1,A\n")
    # Both columns are there, so the missing list must be empty
    assert check_columns(csv_file, ["order_id", "customer_id"]) == []


# Test 2: a file without customer_id should report customer_id
def test_missing_column_is_found(tmp_path):
    csv_file = tmp_path / "orders.csv"
    # This fake file has price instead of customer_id
    csv_file.write_text("order_id,price\n1,50\n")
    # So the function must report customer_id as missing
    assert check_columns(csv_file, ["order_id", "customer_id"]) == ["customer_id"]


# Test 3: if the file does not exist, the whole check should fail
def test_missing_file_fails_the_check(tmp_path):
    # Describe a file, but never create it
    sources = [{"name": "orders", "file": "orders.csv", "required_columns": ["order_id"]}]
    # The folder is empty, so the answer must be False
    assert validate_all(tmp_path, sources) is False
