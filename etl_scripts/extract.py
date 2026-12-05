from pathlib import Path

import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
SOURCE_FILE = PROJECT_DIR / "data" / "source" / "listings.csv.gz"


def extract_listings(nrows=None):
    return pd.read_csv(SOURCE_FILE, nrows=nrows, dtype={"license": "string"})


if __name__ == "__main__":
    listings = extract_listings()
    print(listings.shape)