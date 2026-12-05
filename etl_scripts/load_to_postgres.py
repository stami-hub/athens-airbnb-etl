from getpass import getpass

import psycopg

from extract import extract_listings
from transform import transform_listings


INSERT_LISTING = """
INSERT INTO public.listings (
    id, host_id, neighbourhood_cleansed, room_type, property_type,
    accommodates, bedrooms, bathrooms_text, price_eur, minimum_nights,
    availability_365, number_of_reviews, last_review, review_scores_rating,
    bathrooms_count
)
VALUES (
    %(id)s, %(host_id)s, %(neighbourhood_cleansed)s, %(room_type)s,
    %(property_type)s, %(accommodates)s, %(bedrooms)s, %(bathrooms_text)s,
    %(price_eur)s, %(minimum_nights)s, %(availability_365)s,
    %(number_of_reviews)s, CAST(%(last_review)s AS DATE),
    %(review_scores_rating)s, %(bathrooms_count)s
)
ON CONFLICT (id) DO NOTHING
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
