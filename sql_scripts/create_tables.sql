-- Create the table that stores one row per Airbnb listing.
CREATE TABLE IF NOT EXISTS public.listings (
    id BIGINT PRIMARY KEY,
    host_id BIGINT,
    neighbourhood_cleansed TEXT,
    room_type TEXT,
    property_type TEXT,
    accommodates INTEGER,
    bedrooms INTEGER,
    bathrooms_text TEXT,
    price_eur NUMERIC(10, 2),
    minimum_nights INTEGER,
    availability_365 INTEGER CHECK (availability_365 BETWEEN 0 AND 365),
    number_of_reviews INTEGER,
    last_review DATE,
    review_scores_rating NUMERIC(4, 2),
    review_scores_location NUMERIC(4, 2),
    bathrooms_count NUMERIC(5, 1)
);