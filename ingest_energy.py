"""
Energy Consumption Data Ingestion Module

Generates realistic energy consumption data for US regions.
In production, this would connect to EIA API or data warehouse.
Currently generates synthetic but realistic data based on consumption patterns.

Features:
- Hourly energy consumption data
- Regional breakdown (Northeast, Midwest, South, Southwest, Pacific)
- Realistic patterns (peaks during business hours, seasonal variation)
"""

import pandas as pd
import numpy as np
import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/energy_ingestion.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class EnergyDataGenerator:
    """
    Generates realistic energy consumption data for analysis.
    """
    
    # Base load by region (MWh per hour, typical values)
    REGION_BASE_LOADS = {
        'Northeast': 15000,
        'Midwest': 12000,
        'South': 16000,
        'Southwest': 8000,
        'Pacific': 10000
    }
    
    # Seasonal multipliers (higher in summer/winter, lower in spring/fall)
    SEASONAL_FACTORS = {
        1: 1.15,   # January - winter
        2: 1.12,   # February
        3: 0.95,   # March
        4: 0.88,   # April
        5: 0.92,   # May
        6: 1.08,   # June - summer
        7: 1.18,   # July - peak summer
        8: 1.15,   # August
        9: 1.00,   # September
        10: 0.95,  # October
        11: 1.02,  # November
        12: 1.12   # December - winter
    }
    
    # Hourly demand pattern (multiplier by hour of day)
    HOURLY_PATTERN = np.array([
        0.75, 0.68, 0.65, 0.64, 0.65, 0.70,  # 00-05: Night/early morning
        0.85, 0.95, 1.05, 1.10, 1.12, 1.13,  # 06-11: Morning peak
        1.12, 1.10, 1.08, 1.07, 1.08, 1.12,  # 12-17: Afternoon
        1.15, 1.18, 1.20, 1.18, 1.10, 0.95   # 18-23: Evening peak then decline
    ])
    
    def __init__(self, output_dir: str = 'data/raw'):
        """Initialize the energy data generator."""
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"Initialized EnergyDataGenerator with output directory: {self.output_dir}")
    
    def generate_energy_data(
        self,
        start_date: str = None,
        end_date: str = None,
        regions: List[str] = None
    ) -> pd.DataFrame:
        """
        Generate realistic energy consumption data.
        
        Args:
            start_date: Start date (YYYY-MM-DD). Default: 365 days ago
            end_date: End date (YYYY-MM-DD). Default: today
            regions: List of regions to generate data for
        
        Returns:
            DataFrame with synthetic energy consumption data
        """
        if regions is None:
            regions = list(self.REGION_BASE_LOADS.keys())
        
        # Set default dates
        if end_date is None:
            end_date = datetime.now().strftime('%Y-%m-%d')
        if start_date is None:
            start_date = (datetime.now() - timedelta(days=365)).strftime('%Y-%m-%d')
        
        start_datetime = pd.to_datetime(start_date)
        end_datetime = pd.to_datetime(end_date)
        
        all_records = []
        
        for region in regions:
            logger.info(f"Generating data for region: {region}")
            
            base_load = self.REGION_BASE_LOADS[region]
            current_date = start_datetime
            
            while current_date <= end_datetime:
                month = current_date.month
                seasonal_factor = self.SEASONAL_FACTORS[month]
                
                # Add day-of-week effect (weekends slightly lower)
                day_of_week_factor = 0.95 if current_date.weekday() >= 5 else 1.0
                
                # Generate hourly data for the day
                for hour in range(24):
                    timestamp = current_date.replace(hour=hour, minute=0, second=0)
                    
                    # Calculate energy consumption
                    hourly_factor = self.HOURLY_PATTERN[hour]
                    
                    # Add random variation (±5%)
                    random_variation = np.random.normal(1.0, 0.05)
                    
                    # Calculate final consumption
                    energy_consumption = (
                        base_load *
                        seasonal_factor *
                        day_of_week_factor *
                        hourly_factor *
                        random_variation
                    )
                    
                    # Add occasional spikes/drops (weather events, maintenance)
                    if np.random.random() < 0.02:  # 2% chance of anomaly
                        energy_consumption *= np.random.uniform(0.85, 1.15)
                    
                    all_records.append({
                        'timestamp': timestamp,
                        'region': region,
                        'energy_consumption_mwh': max(0, energy_consumption),  # No negative values
                        'day_of_week': current_date.strftime('%A'),
                        'hour': hour,
                        'month': month
                    })
                
                current_date += timedelta(days=1)
            
            logger.info(f"✓ Generated data for {region}")
        
        df = pd.DataFrame(all_records)
        logger.info(f"Generated {len(df)} energy consumption records")
        
        return df
    
    def save_raw_data(self, df: pd.DataFrame, filename: str = 'energy_raw.csv') -> None:
        """
        Save raw energy data to CSV.
        
        Args:
            df: DataFrame to save
            filename: Output filename
        """
        output_path = self.output_dir / filename
        
        try:
            df.to_csv(output_path, index=False)
            logger.info(f"Saved {len(df)} records to {output_path}")
        except Exception as e:
            logger.error(f"Failed to save data: {e}")
            raise
    
    def generate_sample_csv(self, filename: str = 'energy_sample.csv') -> None:
        """
        Generate a sample CSV file for testing (small dataset).
        
        Args:
            filename: Output filename
        """
        logger.info("Generating sample CSV for testing...")
        
        # Generate 7 days of data
        start_date = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
        end_date = datetime.now().strftime('%Y-%m-%d')
        
        df = self.generate_energy_data(
            start_date=start_date,
            end_date=end_date,
            regions=['Northeast', 'Midwest']
        )
        
        output_path = self.output_dir / filename
        df.to_csv(output_path, index=False)
        logger.info(f"Sample CSV saved to {output_path}")


def main():
    """Main execution function."""
    logger.info("=" * 60)
    logger.info("Starting Energy Data Generation Pipeline")
    logger.info("=" * 60)
    
    try:
        # Initialize generator
        generator = EnergyDataGenerator(output_dir='data/raw')
        
        # Generate full year of data
        energy_df = generator.generate_energy_data()
        
        # Save raw data
        if not energy_df.empty:
            generator.save_raw_data(energy_df)
            logger.info("Energy data generation completed successfully")
        else:
            logger.error("No data generated")
    
    except Exception as e:
        logger.error(f"Pipeline failed: {e}", exc_info=True)
        raise


if __name__ == '__main__':
    main()
