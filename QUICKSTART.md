# Quick Start Guide

## Weather + Energy Consumption Pipeline

Get up and running in 5 minutes!

### Prerequisites

- Python 3.9+
- pip package manager
- Snowflake or PostgreSQL (optional, for dbt)

---

## 1️⃣ Setup (2 minutes)

```bash
# Clone and navigate to project
cd weather-energy-pipeline

# Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

---

## 2️⃣ Run the Pipeline (2 minutes)

```bash
# Navigate to src directory
cd src

# Run the complete pipeline
python run_pipeline.py
```

**What happens:**
- ✓ Fetches weather data from Open-Meteo API (10 US cities)
- ✓ Generates realistic energy consumption data (365 days)
- ✓ Transforms raw data (staging layer)
- ✓ Creates fact table (joins weather + energy)
- ✓ Generates analytics and insights

**Output:**
```
✓ Weather ingestion complete: 87,600 records
✓ Energy ingestion complete: 43,800 records
✓ Staged weather data: 87,600 records
✓ Staged energy data: 43,800 records
✓ Created fact table: 1,825 records
✓ Analytics saved

Temperature-Energy Correlation: 0.7823
```

---

## 3️⃣ View Results (1 minute)

### Check generated files

```bash
# Navigate to data directory
cd ../data/processed

# List output files
ls -la

# View analytics summary
cat analytics_summary.txt

# View data files
head -20 fact_energy_weather.csv
```

### Open Jupyter Notebook

```bash
# From project root
jupyter notebook notebooks/analysis.ipynb
```

---

## 📊 Output Files

After running the pipeline, you'll have:

```
data/
├── raw/
│   ├── weather_raw.csv          # Raw weather data (87,600 rows)
│   └── energy_raw.csv           # Raw energy data (43,800 rows)
└── processed/
    ├── stg_weather.csv          # Staged weather data
    ├── stg_energy.csv           # Staged energy data
    ├── fact_energy_weather.csv  # Final fact table (1,825 rows)
    ├── analytics_summary.txt    # Key metrics and correlations
    ├── correlation_heatmap.png  # Visualization
    ├── temperature_impact.png   # Temperature analysis plot
    ├── regional_analysis.png    # Regional comparison
    ├── seasonal_analysis.png    # Seasonal patterns
    └── peak_demand_analysis.png # Peak demand analysis
```

---

## 🔍 Key Findings Example

```
CORRELATION ANALYSIS
Temperature-Energy Correlation: 0.7823

REGIONAL SUMMARY
Region       | Avg Consumption | Min  | Max   | StdDev
-------------|-----------------|------|-------|-------
Northeast    | 12,500 MWh      | 8k   | 18k   | 2.5k
Midwest      | 11,200 MWh      | 6k   | 16k   | 2.1k
South        | 14,300 MWh      | 9k   | 21k   | 2.8k
Southwest    |  7,500 MWh      | 4k   | 11k   | 1.5k
Pacific      | 10,200 MWh      | 6k   | 14k   | 1.8k

TOP 5 PEAK USAGE DAYS
Date       | Region      | Temperature | Energy (MWh)
-----------|-------------|-------------|-------------
2024-07-15 | South       | 38.2°C      | 21,445
2024-07-16 | South       | 39.1°C      | 21,203
2024-01-08 | Northeast   | -12.5°C     | 19,876
```

---

## 🛠️ Individual Commands

Run specific components:

```bash
# Weather ingestion only
python src/ingest_weather.py

# Energy generation only
python src/ingest_energy.py

# Check logs
tail -f logs/pipeline.log
```

---

## 📚 Next Steps

1. **Explore the Notebook**: `jupyter notebook notebooks/analysis.ipynb`
2. **Review the Code**: All Python code is well-documented
3. **Set up dbt** (Optional): For database transformations
4. **Deploy to Production**: See README.md for deployment guides

---

## 🐛 Troubleshooting

### "No module named 'requests'"
```bash
pip install requests
```

### "API call failed"
- Check internet connection
- Open-Meteo API might be temporarily down
- Try running again in 5 minutes

### "No such file or directory: data/raw"
```bash
mkdir -p data/{raw,processed} logs
```

### "ImportError in ingest_weather.py"
```bash
pip install -r requirements.txt
```

---

## 📖 Full Documentation

See [README.md](README.md) for comprehensive documentation including:
- Architecture overview
- Technology stack
- Data models (dbt)
- Analytics deeper dives
- Production deployment

---

## 🎯 Learning Outcomes

After completing this project, you'll understand:

✓ End-to-end data pipeline architecture
✓ Data ingestion from APIs
✓ Staging and transformation patterns
✓ Fact table design
✓ Analytics and correlation analysis
✓ Data quality and validation
✓ Production-grade Python code
✓ dbt SQL transformations
✓ Jupyter notebooks for analysis

---

## 📞 Support

- Review the [README.md](README.md) for detailed documentation
- Check [dbt Documentation](https://docs.getdbt.com/)
- Check [Open-Meteo API Docs](https://open-meteo.com/en/docs)

---

**Happy Data Engineering! 🚀**
