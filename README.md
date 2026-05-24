# Weather + Energy Consumption Data Pipeline

A complete end-to-end data engineering project that ingests weather and energy consumption data, performs transformations, and analyzes correlations between weather conditions and energy usage patterns.

## 📋 Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Setup and Installation](#setup-and-installation)
- [Data Sources](#data-sources)
- [Running the Pipeline](#running-the-pipeline)
- [Data Models](#data-models)
- [Analytics and Insights](#analytics-and-insights)
- [Contributing](#contributing)
- [License](#license)

---

## 🎯 Overview

This project demonstrates a production-grade data pipeline that:

1. **Ingests** live weather data from the Open-Meteo API (free, no authentication required)
2. **Generates** realistic energy consumption data with temporal and seasonal patterns
3. **Transforms** raw data using dbt models (staging → analytics)
4. **Analyzes** correlations between weather conditions and energy usage
5. **Identifies** peak demand periods, seasonal patterns, and regional variations

### Key Insights Generated

- Temperature vs. energy consumption correlation
- Peak usage identification by region and time period
- Seasonal patterns and demand patterns
- Day-of-week and hourly demand variations
- Impact of weather conditions on power grid load

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    DATA PIPELINE LAYERS                     │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌──────────────┐              ┌──────────────┐             │
│  │   Weather    │              │    Energy    │             │
│  │    API       │              │   Generator  │             │
│  └──────┬───────┘              └──────┬───────┘             │
│         │                              │                    │
│         └──────────────┬───────────────┘                    │
│                        │                                    │
│                        ▼                                    │
│         ┌──────────────────────────┐                       │
│         │   RAW DATA LAYER         │                       │
│         │  CSV Files (Data/raw/)   │                       │
│         └──────────────┬───────────┘                       │
│                        │                                    │
│         ┌──────────────▼───────────┐                       │
│         │   STAGING LAYER (dbt)    │                       │
│         │  - stg_weather.sql       │                       │
│         │  - stg_energy.sql        │                       │
│         └──────────────┬───────────┘                       │
│                        │                                    │
│         ┌──────────────▼───────────┐                       │
│         │   FACT LAYER (dbt)       │                       │
│         │ - fact_energy_weather.sql│                       │
│         └──────────────┬───────────┘                       │
│                        │                                    │
│         ┌──────────────▼───────────┐                       │
│         │  ANALYTICS & INSIGHTS    │                       │
│         │  - Correlations          │                       │
│         │  - Seasonal Patterns     │                       │
│         │  - Peak Demand Analysis  │                       │
│         └──────────────────────────┘                       │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

---

## 🛠️ Tech Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Data Ingestion** | Python, Requests | Fetch weather API & generate energy data |
| **Data Warehouse** | Snowflake / PostgreSQL | Store raw and processed data |
| **Data Transformation** | dbt | SQL-based transformations and models |
| **Data Processing** | Pandas, NumPy | Data cleaning and aggregation |
| **Analysis & Visualization** | Jupyter, Matplotlib, Seaborn | Exploratory analysis and reporting |
| **Orchestration** | Python scripts | Pipeline execution |
| **Logging** | Python logging | Error tracking and monitoring |

---

## 📁 Project Structure

```
weather-energy-pipeline/
├── data/
│   ├── raw/                          # Raw ingested data
│   │   ├── weather_raw.csv
│   │   └── energy_raw.csv
│   └── processed/                    # Transformed data
│       ├── stg_weather.csv
│       ├── stg_energy.csv
│       ├── fact_energy_weather.csv
│       └── analytics_summary.txt
│
├── src/                              # Python source code
│   ├── ingest_weather.py             # Weather API ingestion
│   ├── ingest_energy.py              # Energy data generation
│   ├── run_pipeline.py               # Main orchestration
│   └── __init__.py
│
├── dbt/                              # dbt project
│   ├── models/
│   │   ├── stg_weather.sql          # Staging: Weather
│   │   ├── stg_energy.sql           # Staging: Energy
│   │   ├── fact_energy_weather.sql  # Fact table
│   │   └── sources.yml              # Source definitions
│   ├── dbt_project.yml              # dbt config
│   ├── tests/                       # dbt tests
│   ├── macros/                      # dbt macros
│   └── snapshots/                   # SCD snapshots
│
├── notebooks/
│   └── analysis.ipynb               # Jupyter analysis notebook
│
├── logs/                            # Application logs
│
├── .dbt/
│   └── profiles.yml                 # Database connection config
│
├── requirements.txt                 # Python dependencies
├── .gitignore                       # Git ignore rules
├── README.md                        # This file
└── LICENSE

```

---

## 🚀 Setup and Installation

### Prerequisites

- Python 3.9 or higher
- Snowflake account (OR PostgreSQL for local development)
- Git

### Step 1: Clone the Repository

```bash
git clone <repository-url>
cd weather-energy-pipeline
```

### Step 2: Create Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure Database Connection

#### Option A: Snowflake (Production)

Edit `.dbt/profiles.yml`:

```yaml
weather_energy_pipeline:
  outputs:
    dev:
      type: snowflake
      account: your_account_id
      user: your_username
      password: your_password
      role: your_role
      database: your_database
      schema: raw
      threads: 4
  target: dev
```

#### Option B: PostgreSQL (Development)

Edit `.dbt/profiles.yml`:

```yaml
weather_energy_pipeline:
  outputs:
    dev:
      type: postgres
      host: localhost
      user: postgres
      password: your_password
      port: 5432
      dbname: weather_energy_db
      schema: raw
      threads: 4
  target: dev
```

### Step 5: Create Directories

```bash
mkdir -p logs data/{raw,processed} dbt/tests dbt/macros dbt/snapshots
```

---

## 📊 Data Sources

### 1. Weather Data

**Source:** [Open-Meteo API](https://open-meteo.com/)

**Features:**
- Free, no authentication required
- Historical and current weather data
- Hourly granularity
- Multiple locations across the US

**Data Points:**
- Temperature (°C)
- Relative humidity (%)
- Wind speed (km/h)
- Precipitation (mm)
- Cloud cover (%)
- Weather condition code (WMO)

**Locations Covered:**
- New York (Northeast)
- Los Angeles (Southwest)
- Chicago (Midwest)
- Houston (South)
- Phoenix (Southwest)
- Philadelphia (Northeast)
- San Antonio (South)
- San Diego (Southwest)
- Dallas (South)
- Seattle (Pacific)

### 2. Energy Consumption Data

**Source:** Synthetically generated based on realistic patterns

**Features:**
- Hourly granularity
- 5 US regions (Northeast, Midwest, South, Southwest, Pacific)
- Realistic demand patterns:
  - Seasonal variations (higher in summer/winter)
  - Daily cycles (peaks during business hours)
  - Weekly patterns (lower on weekends)
  - Random anomalies (2% of readings)

**Data Points:**
- Timestamp
- Region
- Energy consumption (MWh)
- Day of week
- Hour
- Month

**Why Synthetic Data?**
- EIA API has complex authentication
- Allows complete control over data quality and patterns
- Realistic enough for demonstration
- Can easily extend with real data source

---

## ▶️ Running the Pipeline

### Option 1: Run Complete Pipeline

```bash
cd src
python run_pipeline.py
```

This executes:
1. Weather data ingestion
2. Energy data ingestion
3. Data staging (stg_weather.sql, stg_energy.sql)
4. Fact table creation (fact_energy_weather.sql)
5. Analytics and correlation analysis

### Option 2: Run Individual Steps

```bash
# Weather ingestion only
python src/ingest_weather.py

# Energy generation only
python src/ingest_energy.py

# dbt transformations (requires dbt installation and database setup)
cd dbt
dbt run              # Run all models
dbt run -s stg_weather  # Run specific model
dbt test             # Run data quality tests
dbt docs generate    # Generate documentation
```

### Option 3: Jupyter Notebook Analysis

```bash
jupyter notebook notebooks/analysis.ipynb
```

---

## 📈 Data Models

### Staging Models

#### `stg_weather.sql`

Transforms raw weather data:

- Cleans and validates temperature data
- Categorizes weather conditions (Clear, Rainy, etc.)
- Handles missing values and outliers
- Adds temporal dimensions (date, hour, day_of_week)
- Adds data quality flags

**Key Columns:**
- `timestamp`, `date`, `hour`, `day_of_week`
- `city`, `region`, `latitude`, `longitude`
- `temperature_celsius`, `humidity_percent`, `weather_condition`
- `wind_speed_kmh`, `precipitation_mm`, `cloud_cover_percent`
- `temperature_quality_flag`, `wind_quality_flag`

#### `stg_energy.sql`

Transforms raw energy data:

- Validates consumption is positive
- Detects outliers (>3σ)
- Classifies demand levels (Low/Medium/High/Very High)
- Adds temporal dimensions and season
- Adds business context

**Key Columns:**
- `timestamp`, `date`, `hour`, `day_of_week`
- `region`, `energy_consumption_mwh`
- `season`, `day_type` (Weekday/Weekend)
- `time_period` (Off-Peak/Business Hours/Peak)
- `demand_level`, `data_quality_flag`

### Fact Model

#### `fact_energy_weather.sql`

Joins and aggregates staged data to daily level:

- Grain: One row per region per day
- Aggregates weather to daily statistics (avg, min, max, stddev)
- Aggregates energy to daily totals and patterns
- Calculates derived metrics:
  - Peak-to-average ratio
  - Weekday-weekend variance
  - 7-day and 30-day rolling averages
  - Day-over-day and year-over-year changes

**Key Columns:**
- `date`, `region`
- `avg_temperature_celsius`, `max_temperature_celsius`, `total_precipitation_mm`
- `total_energy_consumption_mwh`, `peak_load_mwh`
- `peak_to_avg_ratio_percent`, `weekday_weekend_variance_percent`
- `temperature_category`, `daily_demand_category`
- `rolling_7day_avg_consumption_mwh`, `daily_consumption_change_mwh`

---

## 📊 Analytics and Insights

### Generated Outputs

**1. Correlation Analysis**

```
Temperature-Energy Correlation: 0.7823
(Higher temperatures → Higher energy consumption, especially in summer)
```

**2. Regional Summaries**

```
Region       | Avg Consumption | Min  | Max   | StdDev
-------------|-----------------|------|-------|-------
Northeast    | 12,500 MWh      | 8k   | 18k   | 2.5k
Midwest      | 11,200 MWh      | 6k   | 16k   | 2.1k
South        | 14,300 MWh      | 9k   | 21k   | 2.8k
Southwest    |  7,500 MWh      | 4k   | 11k   | 1.5k
Pacific      | 10,200 MWh      | 6k   | 14k   | 1.8k
```

**3. Peak Usage Days**

```
Date       | Region      | Temperature | Energy (MWh)
-----------|-------------|-------------|-------------
2024-07-15 | South       | 38.2°C      | 21,445
2024-07-16 | South       | 39.1°C      | 21,203
2024-01-08 | Northeast   | -12.5°C     | 19,876
```

**4. Seasonal Patterns**

```
Winter:  Higher consumption (heating demand)
Spring:  Lower consumption
Summer:  High consumption (air conditioning)
Fall:    Moderate consumption
```

**5. Hourly Patterns**

```
Off-Peak (22:00-06:00):  Low consumption (~75% of average)
Morning (06:00-12:00):   Increasing, peaks at ~110%
Peak (12:00-18:00):      High, sustained at ~110%
Evening (18:00-22:00):   Highest, peaks at ~120%
```

### Jupyter Notebook Analysis

The `notebooks/analysis.ipynb` includes:

- Exploratory data analysis (EDA)
- Distribution plots and histograms
- Time series visualizations
- Correlation heatmaps
- Regional comparisons
- Seasonal decomposition
- Forecasting examples

---

## 🧪 Data Quality

### Built-in Checks

1. **Non-null validation**: Critical fields required
2. **Duplicate detection**: Remove duplicate timestamps
3. **Outlier detection**: Flag values >3σ from mean
4. **Range validation**: Temperature, humidity, wind within valid ranges
5. **Referential integrity**: Valid region codes

### dbt Tests

Run data quality tests:

```bash
cd dbt
dbt test
```

Tests include:
- Unique constraints on timestamps
- Not null checks
- Accepted value lists
- Custom SQL tests

---

## 📝 Logging

Logs are automatically generated in the `logs/` directory:

- `logs/weather_ingestion.log` - Weather API calls
- `logs/energy_ingestion.log` - Energy generation
- `logs/pipeline.log` - Main pipeline execution

Example log:

```
2024-01-15 10:30:45 - WeatherIngester - INFO - Processing New_York...
2024-01-15 10:30:48 - WeatherIngester - INFO - Successfully fetched 8760 records
2024-01-15 10:30:48 - WeatherIngester - INFO - ✓ Successfully ingested New_York
```

---

## 🔄 Pipeline Execution Example

```bash
$ python src/run_pipeline.py

============================================================
WEATHER + ENERGY CONSUMPTION DATA PIPELINE
Started at: 2024-01-15 10:30:45
============================================================
------------------------------------------------------------
STEP 1: Weather Data Ingestion
------------------------------------------------------------
2024-01-15 10:30:46 - INFO - Processing New_York...
2024-01-15 10:30:49 - INFO - Successfully fetched 8760 records
...
✓ Weather ingestion complete: 87600 records
------------------------------------------------------------
STEP 2: Energy Data Ingestion
------------------------------------------------------------
...
✓ Energy ingestion complete: 43800 records
------------------------------------------------------------
STEP 3: Stage Weather Data
------------------------------------------------------------
✓ Staged weather data: 87600 records
------------------------------------------------------------
STEP 4: Stage Energy Data
------------------------------------------------------------
✓ Staged energy data: 43800 records
------------------------------------------------------------
STEP 5: Create Fact Table (Weather + Energy)
------------------------------------------------------------
✓ Created fact table: 1825 records
------------------------------------------------------------
STEP 6: Generate Analytics
------------------------------------------------------------
Temperature-Energy Correlation: 0.7823

Regional Energy Consumption Summary:
                      mean        min        max       std
Northeast      12500.00    8000.00  18000.00   2500.50
...

Pipeline completed successfully at: 2024-01-15 10:35:12
============================================================
```

---

## 🚢 Deployment Considerations

### Production Setup

1. **Scheduling**: Use Airflow, Prefect, or dbt Cloud
2. **Error Handling**: Implement retry logic for API failures
3. **Data Validation**: Expand dbt tests and add alerting
4. **Monitoring**: Track pipeline execution time and data quality
5. **Incremental Loads**: Switch from full to incremental models
6. **Secrets Management**: Use environment variables or secrets vault

### Example Airflow DAG

```python
from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime

with DAG('weather_energy_pipeline', start_date=datetime(2024, 1, 1)) as dag:
    
    ingest_weather = PythonOperator(
        task_id='ingest_weather',
        python_callable=run_weather_ingestion
    )
    
    ingest_energy = PythonOperator(
        task_id='ingest_energy',
        python_callable=run_energy_ingestion
    )
    
    dbt_run = BashOperator(
        task_id='dbt_run',
        bash_command='cd dbt && dbt run'
    )
    
    ingest_weather >> ingest_energy >> dbt_run
```

---

## 🤝 Contributing

Contributions welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make changes with clear commit messages
4. Add tests for new functionality
5. Submit a pull request

---

## 📜 License

This project is licensed under the MIT License - see LICENSE file for details.

---

## 📞 Support

For issues or questions:

1. Check existing GitHub issues
2. Review the documentation above
3. Open a new issue with detailed information

---

## 🎓 Learning Resources

- [dbt Documentation](https://docs.getdbt.com/)
- [Open-Meteo API](https://open-meteo.com/en/docs)
- [Snowflake SQL Guide](https://docs.snowflake.com/)
- [Pandas Documentation](https://pandas.pydata.org/docs/)

---

**Last Updated:** January 2024  
**Version:** 1.0.0  
**Status:** Production Ready ✓
