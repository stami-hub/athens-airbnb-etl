# Athens Airbnb ETL Pipeline

**Author:** Stamatios Alafakis

This project extracts Airbnb listing data for Athens, Greece, cleans it with
Python and pandas, and loads it into PostgreSQL with Psycopg. The final table
contains one row per listing and supports neighbourhood-level analysis.

![ETL workflow](documentation/etl_flow.png)

## Data source

The project uses the [Inside Airbnb Athens listings snapshot from 22 September 2026](https://data.insideairbnb.com/greece/attica/athens/2026-09-22/data/listings.csv.gz).
Download it to `data/source/listings.csv.gz` and keep it compressed.
The original file is excluded from Git. Source data is provided by
[Inside Airbnb](https://insideairbnb.com/get-the-data/) under CC BY 4.0.

## How to run

1. From the repository root, install the Python dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```

2. In your local PostgreSQL instance, use an administrator account to create the
   database and the loader account. Run each statement separately. Replace the
   example password with your own local password:

   ```sql
   CREATE DATABASE athens_airbnb;
   CREATE ROLE athens_etl WITH LOGIN PASSWORD 'replace-with-your-local-password';
   ```

3. Connect to `athens_airbnb` as the administrator and run
   [`sql_scripts/create_tables.sql`](sql_scripts/create_tables.sql). Then grant
   the loader account access to the table:

   ```sql
   GRANT CONNECT ON DATABASE athens_airbnb TO athens_etl;
   GRANT USAGE ON SCHEMA public TO athens_etl;
   GRANT SELECT, INSERT, UPDATE ON TABLE public.listings TO athens_etl;
   ```

4. Run the pipeline from the repository root. Enter the `athens_etl` password
   when prompted. The loader connects to `localhost:5432`.

   ```bash
   python etl_scripts/load_to_postgres.py
   ```

5. Run the three queries in
   [`sql_scripts/validation_queries.sql`](sql_scripts/validation_queries.sql)
   against `athens_airbnb`.

## Success criteria

| Check | Expected result for this snapshot |
| --- | ---: |
| Load at least 10,000 rows and match the transformed row count | 15,134 rows |
| Store one row per listing ID | 15,134 distinct IDs |
| Preserve unknown prices as SQL `NULL` | 920 listings without a price |
| Load the available location ratings | 13,149 listings with a location rating |

## Analysis questions

1. Which neighbourhoods have the highest median nightly price for entire homes?
2. What share of listings in each neighbourhood comes from hosts with at least
   five listings across Athens?
3. How do prices, ratings and calendar availability vary by neighbourhood and
   room type, and how are price and availability correlated within each group?

Calendar availability shows the days listed as open for booking. Price and
availability correlation is descriptive and is not a direct measure of demand.

See the [cleaning rules](documentation/cleaning_rules.md) for the transformation
decisions and treatment of missing values.