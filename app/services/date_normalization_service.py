import pandas as pd
from dateutil import parser
import datetime

def normalize_date(value, debug=False):
    try:
        parsed = parser.parse(str(value), fuzzy=True)
        normalized = parsed.strftime("%b-%Y")
        if debug:
            print(f"    Date parse: '{value}' → {parsed} → '{normalized}'")
        return normalized
    except Exception as e:
        if debug:
            print(f"    Date parse FAILED: '{value}' → {e}")
        return None
