# Data Cleaning Rules

The pipeline processes the Inside Airbnb listings snapshot for Athens,
Greece, dated 22 September 2026. Each output row represents one listing.

| Field | Rule | Reason |
| --- | --- | --- |
| Source columns | Select the 15 source fields used by the project and derive `bathrooms_count`, for 16 output columns. | Keep the fields needed for analysis. |
| Nightly price | Remove the `$` formatting symbol and thousands separators, convert the value to a number, and rename the field to `price_eur`. Keep missing or unparseable prices as null. | Calculate price statistics in euros while keeping listings with unknown prices. |
| Bathroom count | Extract the number at the start of `bathrooms_text`, including decimals such as `1.5`. Keep the original description. If no number can be extracted, leave the count as null. | Compare bathroom counts while preserving details such as shared or private access. |
| Last review | Convert `last_review` to a PostgreSQL `DATE` during loading. Keep missing review dates as null. | Store review dates as dates and preserve missing information. |
| Ratings | Keep `review_scores_rating` and `review_scores_location` as separate fields. Preserve missing ratings as null. | Compare the overall listing rating and the location rating separately. |
| Calendar availability | Keep `availability_365` as a day count. PostgreSQL checks that recorded values are between 0 and 365. | Compare calendar availability across listings. |

## Validation results

- 15,134 listings loaded into PostgreSQL, with one row per listing ID.
- 920 listings had no nightly price.
- 13,149 listings had a location rating.

`availability_365` counts days shown as available in the listing calendar.
It does not distinguish booked dates from dates blocked by the host.