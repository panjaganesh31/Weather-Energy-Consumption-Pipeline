-- Staging model for weather data
-- Transforms raw weather data into a clean, business-ready format
-- 
-- Purpose:
--   - Clean and validate weather data
--   - Remove duplicates
--   - Handle null values
--   - Add useful derived columns
--   - Standardize data types

{{ config(
    materialized='table',
    schema='staging',
    tags=['weather']
) }}

with source_data as (
    select
        timestamp,
        city,
        region,
        latitude,
        longitude,
        temperature_2m,
        relative_humidity_2m,
        weather_code,
        wind_speed_10m,
        precipitation,
        cloudcover,
        -- Add ingestion metadata
        cast(current_timestamp() as timestamp) as loaded_at
    from {{ source('raw', 'weather_raw') }}
),

cleaned_data as (
    select
        timestamp,
        city,
        region,
        latitude,
        longitude,
        -- Round temperatures to 1 decimal
        round(temperature_2m, 1) as temperature_celsius,
        -- Cap humidity between 0-100
        round(least(greatest(relative_humidity_2m, 0), 100), 1) as humidity_percent,
        -- Weather code classification (WMO codes)
        weather_code,
        case
            when weather_code = 0 then 'Clear'
            when weather_code in (1, 2) then 'Mostly Clear'
            when weather_code = 3 then 'Overcast'
            when weather_code in (45, 48) then 'Foggy'
            when weather_code in (51, 53, 55) then 'Light Drizzle'
            when weather_code in (61, 63, 65) then 'Rain'
            when weather_code in (71, 73, 75, 77, 80, 81, 82) then 'Heavy Rain'
            when weather_code in (85, 86) then 'Showers'
            when weather_code in (95, 96, 99) then 'Thunderstorm'
            else 'Unknown'
        end as weather_condition,
        -- Wind speed (cap at reasonable maximum)
        round(least(wind_speed_10m, 150), 1) as wind_speed_kmh,
        -- Precipitation in mm (no negative values)
        greatest(round(precipitation, 2), 0) as precipitation_mm,
        -- Cloud cover percentage
        round(least(greatest(cloudcover, 0), 100), 1) as cloud_cover_percent,
        loaded_at,
        -- Add data quality flags
        case
            when temperature_2m is null then true
            when temperature_2m < -50 or temperature_2m > 60 then true  -- Outliers
            else false
        end as temperature_quality_flag,
        case
            when wind_speed_10m is null then true
            when wind_speed_10m < 0 or wind_speed_10m > 150 then true  -- Outliers
            else false
        end as wind_quality_flag
    from source_data
    where timestamp is not null and city is not null
),

deduped_data as (
    select
        *,
        row_number() over (partition by city, timestamp order by loaded_at desc) as rn
    from cleaned_data
)

-- Final output with deduplication
select
    timestamp,
    cast(timestamp::date as date) as date,
    extract(year from timestamp) as year,
    extract(month from timestamp) as month,
    extract(day from timestamp) as day,
    extract(quarter from timestamp) as quarter,
    extract(doy from timestamp) as day_of_year,
    extract(dow from timestamp) as day_of_week,
    extract(hour from timestamp) as hour,
    case
        when extract(dow from timestamp) in (0, 6) then true
        else false
    end as is_weekend,
    city,
    region,
    latitude,
    longitude,
    temperature_celsius,
    humidity_percent,
    weather_code,
    weather_condition,
    wind_speed_kmh,
    precipitation_mm,
    cloud_cover_percent,
    temperature_quality_flag,
    wind_quality_flag,
    loaded_at
from deduped_data
where rn = 1
order by timestamp, city
