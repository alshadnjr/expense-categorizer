import re

# Store numbers and transaction ids at the end: "#4521", "8842", "*A1B2C3"
_TRAILING_ID = re.compile(r"(?:\s*#\s*\w+|\s+\d{3,}|\*(?=[A-Z0-9]*\d)[A-Z0-9]+)$")


def merchant_key(description: str) -> str:
    """Name shared by every transaction from one merchant, without ids."""
    text = " ".join(str(description).upper().split())
    key = text
    while True:
        shorter = _TRAILING_ID.sub("", key).rstrip()
        if shorter == key:
            return key
        if not shorter:
            return text
        key = shorter
