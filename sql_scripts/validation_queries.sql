-- Query 1: Rank neighbourhoods by median nightly price for entire homes.
WITH neighbourhood_prices AS (
    SELECT
        neighbourhood_cleansed AS neighbourhood,
        COUNT(*) AS priced_listings,
        PERCENTILE_CONT(0.5) WITHIN GROUP (
            ORDER BY price_eur
        ) AS median_price_eur
    FROM public.listings
    -- Include only entire homes with a known price and neighbourhood.
    WHERE room_type = 'Entire home/apt'
      AND neighbourhood_cleansed IS NOT NULL
      AND price_eur IS NOT NULL
    GROUP BY neighbourhood_cleansed
    HAVING COUNT(*) >= 20
)
-- Neighbourhoods with the same median share the same rank.
SELECT
    DENSE_RANK() OVER (ORDER BY median_price_eur DESC) AS price_rank,
    neighbourhood,
    priced_listings,
    ROUND(median_price_eur::numeric, 2) AS median_price_eur
FROM neighbourhood_prices
ORDER BY price_rank, neighbourhood;


-- Query 2: Measure the share of listings from hosts with 5+ listings in Athens.
WITH host_portfolios AS (
    -- Count each host's listings across the whole city.
    SELECT
        host_id,
        COUNT(*) AS athens_listings
    FROM public.listings
    WHERE host_id IS NOT NULL
    GROUP BY host_id
),
neighbourhood_hosts AS (
    -- Count listings from these hosts in each neighbourhood.
    SELECT
        l.neighbourhood_cleansed AS neighbourhood,
        COUNT(*) AS listings_with_known_host,
        COUNT(*) FILTER (
            WHERE h.athens_listings >= 5
        ) AS listings_from_hosts_with_5_plus
    FROM public.listings AS l
    JOIN host_portfolios AS h ON l.host_id = h.host_id
    WHERE l.neighbourhood_cleansed IS NOT NULL
    GROUP BY l.neighbourhood_cleansed
    HAVING COUNT(*) >= 20
)
-- Calculate the percentage among listings with a known host.
SELECT
    neighbourhood,
    listings_with_known_host,
    listings_from_hosts_with_5_plus,
    ROUND(
        100.0 * listings_from_hosts_with_5_plus / listings_with_known_host,
        2
    ) AS share_pct
FROM neighbourhood_hosts
ORDER BY share_pct DESC, listings_with_known_host DESC, neighbourhood;


-- Query 3: Compare prices, ratings and availability by neighbourhood and room type.
SELECT
    neighbourhood_cleansed AS neighbourhood,
    room_type,
    COUNT(*) AS total_listings,
    -- Summarize nightly prices in euros.
    ROUND(AVG(price_eur), 2) AS avg_price_eur,
    ROUND(
        (PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY price_eur))::numeric,
        2
    ) AS median_price_eur,
    MIN(price_eur) AS min_price_eur,
    MAX(price_eur) AS max_price_eur,
    -- Summarize location ratings, overall ratings and calendar availability.
    ROUND(AVG(review_scores_location), 2) AS avg_location_rating,
    ROUND(AVG(review_scores_rating), 2) AS avg_overall_rating,
    ROUND(AVG(availability_365), 1) AS avg_available_days,
    -- Count the listings with both values used to calculate correlation.
    COUNT(*) FILTER (
        WHERE price_eur IS NOT NULL AND availability_365 IS NOT NULL
    ) AS correlation_pairs,
    ROUND(
        CORR(price_eur::double precision, availability_365::double precision)::numeric,
        3
    ) AS price_availability_corr
FROM public.listings
WHERE neighbourhood_cleansed IS NOT NULL
  AND room_type IS NOT NULL
GROUP BY neighbourhood_cleansed, room_type
ORDER BY total_listings DESC, avg_available_days ASC NULLS LAST,
         neighbourhood, room_type;