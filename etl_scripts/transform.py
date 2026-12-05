import pandas as pd
from extract import extract_listings

# Keep the fields we need for the analysis.
COLUMNS = [
    "id",
    "host_id",
    "neighbourhood_cleansed",
    "room_type",
    "property_type",
    "accommodates",
    "bedrooms",
    "bathrooms_text",
    "price",
    "minimum_nights",
    "availability_365",
    "number_of_reviews",
    "last_review",
    "review_scores_rating",
    "review_scores_location",
]


def transform_listings(raw_listings):
    # Copy the selected columns so we can clean them separately.
    listings = raw_listings[COLUMNS].copy()

    # Remove formatting symbols and convert the price to a number.
    price_text = (
        listings["price"]
        .astype("string")
        .str.replace("$", "", regex=False)
        .str.replace(",", "", regex=False)
    )
    listings["price"] = pd.to_numeric(price_text, errors="coerce")

    # Extract the numeric bathroom count from the original description.
    bathroom_text = listings["bathrooms_text"].astype("string").str.strip()
    bathroom_number = bathroom_text.str.extract(r"^(\d+(?:\.\d+)?)", expand=False)
    listings["bathrooms_count"] = pd.to_numeric(bathroom_number, errors="coerce")

    return listings.rename(columns={"price": "price_eur"})


if __name__ == "__main__":
    # Check the result when we run this file directly.
    listings = transform_listings(extract_listings())
    print(listings.shape)
    print(listings["price_eur"].head())
    print("Missing prices:", listings["price_eur"].isna().sum())