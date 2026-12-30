"""
test_validate.py - the practice drill for validate.py.
Makes tiny fake CSV files and checks that the inspector
gives the right answer for good and bad files.
"""
from validate import check_columns, validate_all


# Test 1: a file with every column should report nothing missing
def test_good_file_has_no_missing_columns(tmp_path):
    csv_file = tmp_path / "orders.csv"
    csv_file.write_text("order_id,customer_id\n1,A\n")
    assert check_columns(csv_file, ["order_id", "customer_id"]) == []


# Test 2: a file without customer_id should report customer_id
def test_missing_column_is_found(tmp_path):
    csv_file = tmp_path / "orders.csv"
    csv_file.write_text("order_id,price\n1,50\n")
    assert check_columns(csv_file, ["order_id", "customer_id"]) == ["customer_id"]


# Test 3: if the file does not exist, the whole check should fail
def test_missing_file_fails_the_check(tmp_path):
    sources = [{"name": "orders", "file": "orders.csv", "required_columns": ["order_id"]}]
    assert validate_all(tmp_path, sources) is False