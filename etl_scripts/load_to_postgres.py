from getpass import getpass

import psycopg

from extract import extract_listings
from transform import transform_listings


INSERT_LISTING = """
INSERT INTO public.listings AS target (
    id, host_id, neighbourhood_cleansed, room_type, property_type,
    accommodates, bedrooms, bathrooms_text, price_eur, minimum_nights,
    availability_365, number_of_reviews, last_review, review_scores_rating,
    review_scores_location, bathrooms_count
)
VALUES (
    %(id)s, %(host_id)s, %(neighbourhood_cleansed)s, %(room_type)s,
    %(property_type)s, %(accommodates)s, %(bedrooms)s, %(bathrooms_text)s,
    %(price_eur)s, %(minimum_nights)s, %(availability_365)s,
    %(number_of_reviews)s, CAST(%(last_review)s AS DATE),
    %(review_scores_rating)s, %(review_scores_location)s, %(bathrooms_count)s
)
-- Update the location rating when the listing is already in the table.
ON CONFLICT (id) DO UPDATE
SET review_scores_location = EXCLUDED.review_scores_location
WHERE target.review_scores_location IS DISTINCT FROM EXCLUDED.review_scores_location
"""


if __name__ == "__main__":
    # Read and clean a small sample before loading the full dataset.
    listings = transform_listings(extract_listings())

    # Convert pandas missing values to None so PostgreSQL stores them as NULL.
    rows = listings.astype(object).where(listings.notna(), None)
    records = rows.to_dict(orient="records")

    password = getpass("Password for athens_etl: ")

    with psycopg.connect(
        host="localhost",
        port=5432,
        dbname="athens_airbnb",
        user="athens_etl",
        password=password,
    ) as connection:
        with connection.cursor() as cursor:
            cursor.executemany(INSERT_LISTING, records)
            print("Rows inserted:", cursor.rowcount)
