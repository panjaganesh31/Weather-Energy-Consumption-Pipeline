-- Fact table combining weather and energy consumption data
-- Aggregated to daily level by region
--
-- Purpose:
--   - Join weather and energy data on date and region
--   - Aggregate to daily granularity for correlation analysis
--   - Add business metrics and analytics
--   - Calculate growth and comparative metrics
--
-- Grain: One row per region per day

{{ config(
    materialized='table',
    schema='analytics',
    tags=['fact', 'weather', 'energy'],
    indexes=[
        {'columns': ['date'], 'unique': false},
        {'columns': ['region'], 'unique': false},
        {'columns': ['date', 'region'], 'unique': true}
    ]
) }}

with weather_daily as (
    -- Aggregate weather data to daily level
    select
        date,
        region,
        -- Temperature statistics
        round(avg(temperature_celsius), 2) as avg_temperature_celsius,
        round(min(temperature_celsius), 2) as min_temperature_celsius,
        round(max(temperature_celsius), 2) as max_temperature_celsius,
        round(stddev_samp(temperature_celsius), 2) as stddev_temperature_celsius,
        -- Humidity statistics
        round(avg(humidity_percent), 2) as avg_humidity_percent,
        -- Wind statistics
        round(avg(wind_speed_kmh), 2) as avg_wind_speed_kmh,
        round(max(wind_speed_kmh), 2) as max_wind_speed_kmh,
        -- Precipitation
        round(sum(precipitation_mm), 2) as total_precipitation_mm,
        -- Cloud cover
        round(avg(cloud_cover_percent), 2) as avg_cloud_cover_percent,
        -- Weather condition (most common)
        mode() within group (order by weather_condition) as dominant_weather,
        -- Count of clean records
        count(case when temperature_quality_flag = false then 1 end) as weather_records_count
    from {{ ref('stg_weather') }}
    where temperature_quality_flag = false  -- Only use good quality data
    group by date, region
),

energy_daily as (
    -- Aggregate energy data to daily level
    select
        date,
        region,
        -- Consumption statistics
        round(sum(energy_consumption_mwh), 2) as total_energy_consumption_mwh,
        round(avg(energy_consumption_mwh), 2) as avg_hourly_consumption_mwh,
        round(min(energy_consumption_mwh), 2) as min_hourly_consumption_mwh,
        round(max(energy_consumption_mwh), 2) as max_hourly_consumption_mwh,
        round(stddev_samp(energy_consumption_mwh), 2) as stddev_consumption_mwh,
        -- Peak usage
        round(max(energy_consumption_mwh), 2) as peak_load_mwh,
        -- Off-peak usage
        round(avg(case when time_period = 'Off-Peak' then energy_consumption_mwh end), 2) as avg_offpeak_consumption_mwh,
        -- Business hours usage
        round(avg(case when time_period = 'Business Hours' then energy_consumption_mwh end), 2) as avg_business_hours_consumption_mwh,
        -- Weekday vs weekend
        round(avg(case when day_type = 'Weekday' then energy_consumption_mwh end), 2) as avg_weekday_consumption_mwh,
        round(avg(case when day_type = 'Weekend' then energy_consumption_mwh end), 2) as avg_weekend_consumption_mwh,
        -- Demand classification
        count(case when demand_level = 'Very High' then 1 end) as very_high_demand_hours,
        count(case when demand_level = 'High' then 1 end) as high_demand_hours,
        -- Data quality
        count(case when data_quality_flag = 'CLEAN' then 1 end) as clean_records_count,
        count(case when data_quality_flag = 'NEEDS_REVIEW' then 1 end) as flagged_records_count,
        -- Get first season observed (should be same for whole day)
        max(season) as season
    from {{ ref('stg_energy') }}
    where data_quality_flag = 'CLEAN'  -- Only use clean data
    group by date, region
),

combined_data as (
    select
        w.date,
        extract(year from w.date) as year,
        extract(quarter from w.date) as quarter,
        extract(month from w.date) as month,
        extract(day from w.date) as day,
        extract(dow from w.date) as day_of_week,
        to_char(w.date, 'Day') as day_name,
        case when extract(dow from w.date) in (0, 6) then true else false end as is_weekend,
        e.region,
        -- Weather metrics
        w.avg_temperature_celsius,
        w.min_temperature_celsius,
        w.max_temperature_celsius,
        w.stddev_temperature_celsius,
        w.avg_humidity_percent,
        w.avg_wind_speed_kmh,
        w.max_wind_speed_kmh,
        w.total_precipitation_mm,
        w.avg_cloud_cover_percent,
        w.dominant_weather,
        -- Energy metrics
        e.total_energy_consumption_mwh,
        e.avg_hourly_consumption_mwh,
        e.peak_load_mwh,
        e.avg_offpeak_consumption_mwh,
        e.avg_business_hours_consumption_mwh,
        e.avg_weekday_consumption_mwh,
        e.avg_weekend_consumption_mwh,
        e.very_high_demand_hours,
        e.high_demand_hours,
        -- Derived metrics
        round((e.peak_load_mwh - e.avg_hourly_consumption_mwh) / 
              nullif(e.avg_hourly_consumption_mwh, 0) * 100, 2) as peak_to_avg_ratio_percent,
        round((e.avg_weekday_consumption_mwh - e.avg_weekend_consumption_mwh) /
              nullif(e.avg_weekend_consumption_mwh, 0) * 100, 2) as weekday_weekend_variance_percent,
        -- Temperature classification
        case
            when w.avg_temperature_celsius < 0 then 'Freezing'
            when w.avg_temperature_celsius < 10 then 'Cold'
            when w.avg_temperature_celsius < 20 then 'Mild'
            when w.avg_temperature_celsius < 30 then 'Warm'
            else 'Hot'
        end as temperature_category,
        -- Energy demand classification
        case
            when e.total_energy_consumption_mwh >= percentile_cont(0.9) over (partition by e.region) 
                then 'Very High'
            when e.total_energy_consumption_mwh >= percentile_cont(0.75) over (partition by e.region)
                then 'High'
            when e.total_energy_consumption_mwh >= percentile_cont(0.25) over (partition by e.region)
                then 'Medium'
            else 'Low'
        end as daily_demand_category,
        -- Season
        e.season,
        -- Data quality
        w.weather_records_count,
        e.clean_records_count,
        e.flagged_records_count,
        case
            when e.flagged_records_count = 0 then 'CLEAN'
            else 'HAS_ISSUES'
        end as data_quality_flag
    from weather_daily w
    inner join energy_daily e
        on w.date = e.date
        and w.region = e.region
)

-- Add window functions for trend analysis
select
    *,
    -- 7-day rolling average
    round(
        avg(total_energy_consumption_mwh) over (
            partition by region 
            order by date 
            rows between 6 preceding and current row
        ), 2
    ) as rolling_7day_avg_consumption_mwh,
    -- 30-day rolling average
    round(
        avg(total_energy_consumption_mwh) over (
            partition by region 
            order by date 
            rows between 29 preceding and current row
        ), 2
    ) as rolling_30day_avg_consumption_mwh,
    -- Day-over-day change
    round(
        total_energy_consumption_mwh - lag(total_energy_consumption_mwh) over (
            partition by region 
            order by date
        ), 2
    ) as daily_consumption_change_mwh,
    -- Year-over-year comparison (if applicable)
    round(
        total_energy_consumption_mwh - lag(total_energy_consumption_mwh, 365) over (
            partition by region 
            order by date
        ), 2
    ) as yoy_consumption_change_mwh,
    current_timestamp() as loaded_at
from combined_data
order by date desc, region
