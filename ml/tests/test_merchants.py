import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from merchants import merchant_key


@pytest.mark.parametrize(
    "raw, expected",
    [
        ("STARBUCKS #4521", "STARBUCKS"),
        ("  starbucks   #99 ", "STARBUCKS"),
        ("UBER TRIP 8842", "UBER TRIP"),
        ("AMAZON.COM*A1B2C3", "AMAZON.COM"),
        ("AMAZON.COM*PURCHASE", "AMAZON.COM*PURCHASE"),
        ("SQ *COFFEE HOUSE 1234", "SQ *COFFEE HOUSE"),
        ("7-ELEVEN #12", "7-ELEVEN"),
        ("PHILLIPS 66 #123", "PHILLIPS 66"),
        ("FOREVER 21", "FOREVER 21"),
        ("123456", "123456"),
        ("#4521", "#4521"),
        ("", ""),
    ],
)
def test_merchant_key(raw, expected):
    assert merchant_key(raw) == expected
