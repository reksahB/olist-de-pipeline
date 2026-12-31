"""
test_fx_api.py - a quick check for fx_api.py.
Checks that a date range is cut into months correctly.
It does not call the API or S3.

Run it from the ingestion folder with:  python -m pytest

    15 Jan to 10 Mar -> cut into months -> are there 3 correct pieces?
"""
# date: a calendar day
from datetime import date

# Borrow the function we want to test
from fx_api import split_into_months


# "assert" means "this must be true". If it isn't, the test fails.
def test_dates_are_cut_at_month_end():
    # Cut 15 January to 10 March into months
    months = split_into_months(date(2017, 1, 15), date(2017, 3, 10))
    # We expect exactly these 3 pieces: (first day, last day)
    assert months == [
        (date(2017, 1, 15), date(2017, 1, 31)),
        (date(2017, 2, 1), date(2017, 2, 28)),
        (date(2017, 3, 1), date(2017, 3, 10)),
    ]