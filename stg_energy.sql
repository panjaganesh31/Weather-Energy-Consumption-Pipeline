-- Staging model for energy consumption data
-- Transforms raw energy data into a clean, business-ready format
--
-- Purpose:
--   - Clean and validate energy consumption data
--   - Remove duplicates and outliers
--   - Add business context (day types, season)
--   - Handle null values
--   - Add useful derived columns

{{ config(
    materialized='table',
    schema='staging',
    tags=['energy']
) }}

with source_data as (
    select
        timestamp,
        region,
        energy_consumption_mwh,
        day_of_week,
        hour,
        month,
        cast(current_timestamp() as timestamp) as loaded_at
    from {{ source('raw', 'energy_raw') }}
),

cleaned_data as (
    select
        timestamp,
        region,
        -- Round consumption to 2 decimals
        round(energy_consumption_mwh, 2) as energy_consumption_mwh,
        -- Validate consumption is positive (no negative values)
        case
            when energy_consumption_mwh < 0 then true
            else false
        end as has_negative_consumption,
        -- Flag outliers (values > 3 standard deviations from mean per region)
        case
            when abs(energy_consumption_mwh - avg(energy_consumption_mwh) over (partition by region)) > 
                 3 * stddev(energy_consumption_mwh) over (partition by region) then true
            else false
        end as is_outlier,
        day_of_week,
        hour,
        month,
        loaded_at
    from source_data
    where timestamp is not null and region is not null
),

classified_data as (
    select
        timestamp,
        cast(timestamp::date as date) as date,
        extract(year from timestamp) as year,
        month,
        extract(day from timestamp) as day,
        extract(quarter from timestamp) as quarter,
        extract(doy from timestamp) as day_of_year,
        extract(dow from timestamp) as day_of_week_num,
        day_of_week,
        hour,
        region,
        energy_consumption_mwh,
        has_negative_consumption,
        is_outlier,
        -- Classify season
        case
            when month in (12, 1, 2) then 'Winter'
            when month in (3, 4, 5) then 'Spring'
            when month in (6, 7, 8) then 'Summer'
            when month in (9, 10, 11) then 'Fall'
        end as season,
        -- Classify day type
        case
            when extract(dow from timestamp) in (0, 6) then 'Weekend'
            else 'Weekday'
        end as day_type,
        -- Classify hour as business hours or off-peak
        case
            when hour between 9 and 17 then 'Business Hours'
            when hour between 6 and 21 then 'Peak Hours'
            else 'Off-Peak'
        end as time_period,
        -- Demand magnitude classification
        case
            when energy_consumption_mwh >= percentile_cont(0.9) over (partition by region) then 'Very High'
            when energy_consumption_mwh >= percentile_cont(0.75) over (partition by region) then 'High'
            when energy_consumption_mwh >= percentile_cont(0.25) over (partition by region) then 'Medium'
            else 'Low'
        end as demand_level,
        loaded_at
    from cleaned_data
),

deduped_data as (
    select
        *,
        row_number() over (partition by region, timestamp order by loaded_at desc) as rn
    from classified_data
)

-- Final output with deduplication
select
    timestamp,
    date,
    year,
    quarter,
    month,
    day,
    day_of_year,
    day_of_week_num,
    day_of_week,
    hour,
    region,
    energy_consumption_mwh,
    season,
    day_type,
    time_period,
    demand_level,
    has_negative_consumption,
    is_outlier,
    loaded_at,
    -- Add flags for data quality
    case
        when has_negative_consumption or is_outlier then 'NEEDS_REVIEW'
        else 'CLEAN'
    end as data_quality_flag
from deduped_data
where rn = 1
order by timestamp, region
