"""
Pipeline Orchestration Script

Orchestrates the complete data pipeline:
1. Weather data ingestion
2. Energy data ingestion
3. Data transformations (simulated dbt models)
4. Analytics and correlations

Run this script to execute the entire pipeline.
"""

import sys
import logging
from pathlib import Path
from datetime import datetime
import pandas as pd
import numpy as np

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from ingest_weather import WeatherIngester
from ingest_energy import EnergyDataGenerator

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/pipeline.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class DataPipeline:
    """Main data pipeline orchestrator."""
    
    def __init__(self):
        """Initialize the pipeline."""
        self.raw_dir = Path('data/raw')
        self.processed_dir = Path('data/processed')
        
        # Create necessary directories
        self.raw_dir.mkdir(parents=True, exist_ok=True)
        self.processed_dir.mkdir(parents=True, exist_ok=True)
        Path('logs').mkdir(exist_ok=True)
        
        logger.info("Pipeline initialized")
    
    def run_weather_ingestion(self):
        """Execute weather data ingestion."""
        logger.info("-" * 60)
        logger.info("STEP 1: Weather Data Ingestion")
        logger.info("-" * 60)
        
        try:
            ingester = WeatherIngester(output_dir=str(self.raw_dir))
            weather_df = ingester.ingest_all_locations()
            
            if not weather_df.empty:
                ingester.save_raw_data(weather_df, 'weather_raw.csv')
                logger.info(f"✓ Weather ingestion complete: {len(weather_df)} records")
                return True
            else:
                logger.warning("⚠ Weather ingestion returned empty dataset")
                return False
                
        except Exception as e:
            logger.error(f"✗ Weather ingestion failed: {e}", exc_info=True)
            return False
    
    def run_energy_ingestion(self):
        """Execute energy data ingestion."""
        logger.info("-" * 60)
        logger.info("STEP 2: Energy Data Ingestion")
        logger.info("-" * 60)
        
        try:
            generator = EnergyDataGenerator(output_dir=str(self.raw_dir))
            energy_df = generator.generate_energy_data()
            
            if not energy_df.empty:
                generator.save_raw_data(energy_df, 'energy_raw.csv')
                logger.info(f"✓ Energy ingestion complete: {len(energy_df)} records")
                return True
            else:
                logger.warning("⚠ Energy ingestion returned empty dataset")
                return False
                
        except Exception as e:
            logger.error(f"✗ Energy ingestion failed: {e}", exc_info=True)
            return False
    
    def stage_weather_data(self):
        """Transform raw weather data to staging layer."""
        logger.info("-" * 60)
        logger.info("STEP 3: Stage Weather Data")
        logger.info("-" * 60)
        
        try:
            # Read raw data
            raw_file = self.raw_dir / 'weather_raw.csv'
            if not raw_file.exists():
                logger.error(f"Raw weather file not found: {raw_file}")
                return None
            
            df = pd.read_csv(raw_file)
            
            # Data cleaning and staging
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            
            # Add date column for joining with energy data
            df['date'] = df['timestamp'].dt.date
            df['date'] = pd.to_datetime(df['date'])
            
            # Round temperature to 1 decimal place
            df['temperature_2m'] = df['temperature_2m'].round(1)
            
            # Handle missing values
            df = df.fillna(0)
            
            # Remove duplicate timestamps per location
            df = df.drop_duplicates(subset=['city', 'timestamp'], keep='first')
            
            # Save staged data
            output_file = self.processed_dir / 'stg_weather.csv'
            df.to_csv(output_file, index=False)
            
            logger.info(f"✓ Staged weather data: {len(df)} records saved to {output_file}")
            return df
            
        except Exception as e:
            logger.error(f"✗ Weather staging failed: {e}", exc_info=True)
            return None
    
    def stage_energy_data(self):
        """Transform raw energy data to staging layer."""
        logger.info("-" * 60)
        logger.info("STEP 4: Stage Energy Data")
        logger.info("-" * 60)
        
        try:
            # Read raw data
            raw_file = self.raw_dir / 'energy_raw.csv'
            if not raw_file.exists():
                logger.error(f"Raw energy file not found: {raw_file}")
                return None
            
            df = pd.read_csv(raw_file)
            
            # Data cleaning and staging
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            
            # Add date column for joining with weather data
            df['date'] = df['timestamp'].dt.date
            df['date'] = pd.to_datetime(df['date'])
            
            # Round consumption to 2 decimal places
            df['energy_consumption_mwh'] = df['energy_consumption_mwh'].round(2)
            
            # Remove duplicates
            df = df.drop_duplicates(subset=['region', 'timestamp'], keep='first')
            
            # Save staged data
            output_file = self.processed_dir / 'stg_energy.csv'
            df.to_csv(output_file, index=False)
            
            logger.info(f"✓ Staged energy data: {len(df)} records saved to {output_file}")
            return df
            
        except Exception as e:
            logger.error(f"✗ Energy staging failed: {e}", exc_info=True)
            return None
    
    def create_fact_table(self, weather_df, energy_df):
        """Create fact table joining weather and energy data."""
        logger.info("-" * 60)
        logger.info("STEP 5: Create Fact Table (Weather + Energy)")
        logger.info("-" * 60)
        
        try:
            # Map weather cities to energy regions
            city_to_region = {
                'New_York': 'Northeast',
                'Philadelphia': 'Northeast',
                'Chicago': 'Midwest',
                'Houston': 'South',
                'Dallas': 'South',
                'San_Antonio': 'South',
                'Los_Angeles': 'Southwest',
                'Phoenix': 'Southwest',
                'San_Diego': 'Southwest',
                'Seattle': 'Pacific'
            }
            
            # Add region column to weather data
            weather_df = weather_df.copy()
            weather_df['region'] = weather_df['city'].map(city_to_region)
            
            # Aggregate weather data by date and region (daily averages)
            weather_daily = weather_df.groupby(['date', 'region']).agg({
                'temperature_2m': 'mean',
                'relative_humidity_2m': 'mean',
                'wind_speed_10m': 'mean',
                'precipitation': 'sum',
                'cloudcover': 'mean'
            }).reset_index()
            
            # Aggregate energy data by date and region (daily totals)
            energy_daily = energy_df.groupby(['date', 'region']).agg({
                'energy_consumption_mwh': 'sum'
            }).reset_index()
            
            # Join on date and region
            fact_df = weather_daily.merge(
                energy_daily,
                on=['date', 'region'],
                how='inner'
            )
            
            # Rename and clean columns
            fact_df.columns = [col.lower() for col in fact_df.columns]
            
            # Add derived columns
            fact_df['temp_category'] = pd.cut(
                fact_df['temperature_2m'],
                bins=[-np.inf, 0, 15, 25, 35, np.inf],
                labels=['Freezing', 'Cold', 'Mild', 'Warm', 'Hot']
            )
            
            # Save fact table
            output_file = self.processed_dir / 'fact_energy_weather.csv'
            fact_df.to_csv(output_file, index=False)
            
            logger.info(f"✓ Created fact table: {len(fact_df)} records saved to {output_file}")
            return fact_df
            
        except Exception as e:
            logger.error(f"✗ Fact table creation failed: {e}", exc_info=True)
            return None
    
    def run_analytics(self, fact_df):
        """Generate analytics and insights."""
        logger.info("-" * 60)
        logger.info("STEP 6: Generate Analytics")
        logger.info("-" * 60)
        
        try:
            # Calculate correlations
            correlation = fact_df[['temperature_2m', 'energy_consumption_mwh']].corr()
            
            logger.info(f"Temperature-Energy Correlation: {correlation.iloc[0, 1]:.4f}")
            
            # Regional analysis
            logger.info("\nRegional Energy Consumption Summary:")
            regional_summary = fact_df.groupby('region').agg({
                'energy_consumption_mwh': ['mean', 'min', 'max', 'std']
            }).round(2)
            logger.info(f"\n{regional_summary}")
            
            # Peak usage days
            logger.info("\nTop 5 Peak Energy Consumption Days:")
            top_days = fact_df.nlargest(5, 'energy_consumption_mwh')[
                ['date', 'region', 'temperature_2m', 'energy_consumption_mwh']
            ]
            logger.info(f"\n{top_days.to_string(index=False)}")
            
            # Save analytics summary
            analytics_file = self.processed_dir / 'analytics_summary.txt'
            with open(analytics_file, 'w') as f:
                f.write("=" * 60 + "\n")
                f.write("WEATHER & ENERGY CONSUMPTION ANALYTICS SUMMARY\n")
                f.write("=" * 60 + "\n\n")
                
                f.write("CORRELATION ANALYSIS\n")
                f.write("-" * 60 + "\n")
                f.write(f"Temperature-Energy Correlation: {correlation.iloc[0, 1]:.4f}\n\n")
                
                f.write("REGIONAL SUMMARY\n")
                f.write("-" * 60 + "\n")
                f.write(regional_summary.to_string())
                f.write("\n\n")
                
                f.write("TOP 5 PEAK USAGE DAYS\n")
                f.write("-" * 60 + "\n")
                f.write(top_days.to_string(index=False))
                f.write("\n")
            
            logger.info(f"✓ Analytics saved to {analytics_file}")
            return True
            
        except Exception as e:
            logger.error(f"✗ Analytics generation failed: {e}", exc_info=True)
            return False
    
    def run(self):
        """Execute the complete pipeline."""
        logger.info("=" * 60)
        logger.info("WEATHER + ENERGY CONSUMPTION DATA PIPELINE")
        logger.info(f"Started at: {datetime.now()}")
        logger.info("=" * 60)
        
        # Step 1: Ingestion
        weather_success = self.run_weather_ingestion()
        energy_success = self.run_energy_ingestion()
        
        if not (weather_success and energy_success):
            logger.error("Data ingestion failed, aborting pipeline")
            return False
        
        # Step 2: Staging transformations
        weather_df = self.stage_weather_data()
        energy_df = self.stage_energy_data()
        
        if weather_df is None or energy_df is None:
            logger.error("Data staging failed, aborting pipeline")
            return False
        
        # Step 3: Create fact table
        fact_df = self.create_fact_table(weather_df, energy_df)
        
        if fact_df is None or fact_df.empty:
            logger.error("Fact table creation failed, aborting pipeline")
            return False
        
        # Step 4: Analytics
        self.run_analytics(fact_df)
        
        logger.info("=" * 60)
        logger.info(f"Pipeline completed successfully at: {datetime.now()}")
        logger.info("=" * 60)
        return True


def main():
    """Main entry point."""
    pipeline = DataPipeline()
    success = pipeline.run()
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
