"""
Weather Data Ingestion Module

Fetches hourly weather data from Open-Meteo API for multiple US locations.
Stores raw data in CSV format for further processing.

Free API, no authentication required.
"""

import requests
import pandas as pd
import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional
import json

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/weather_ingestion.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class WeatherIngester:
    """
    Handles weather data ingestion from Open-Meteo API.
    """
    
    BASE_URL = "https://archive-api.open-meteo.com/v1/archive"
    
    # Major US cities with their coordinates (latitude, longitude)
    LOCATIONS = {
        'New_York': {'lat': 40.7128, 'lon': -74.0060, 'region': 'Northeast'},
        'Los_Angeles': {'lat': 34.0522, 'lon': -118.2437, 'region': 'Southwest'},
        'Chicago': {'lat': 41.8781, 'lon': -87.6298, 'region': 'Midwest'},
        'Houston': {'lat': 29.7604, 'lon': -95.3698, 'region': 'South'},
        'Phoenix': {'lat': 33.4484, 'lon': -112.0742, 'region': 'Southwest'},
        'Philadelphia': {'lat': 39.9526, 'lon': -75.1652, 'region': 'Northeast'},
        'San_Antonio': {'lat': 29.4241, 'lon': -98.4936, 'region': 'South'},
        'San_Diego': {'lat': 32.7157, 'lon': -117.1611, 'region': 'Southwest'},
        'Dallas': {'lat': 32.7767, 'lon': -96.7970, 'region': 'South'},
        'Seattle': {'lat': 47.6062, 'lon': -122.3321, 'region': 'Pacific'},
    }
    
    def __init__(self, output_dir: str = 'data/raw'):
        """Initialize the ingester with output directory."""
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"Initialized WeatherIngester with output directory: {self.output_dir}")
    
    def fetch_weather_data(
        self,
        latitude: float,
        longitude: float,
        start_date: str = None,
        end_date: str = None,
        hourly_vars: List[str] = None
    ) -> Optional[pd.DataFrame]:
        """
        Fetch weather data from Open-Meteo API.
        
        Args:
            latitude: Location latitude
            longitude: Location longitude
            start_date: Start date (YYYY-MM-DD). Default: 365 days ago
            end_date: End date (YYYY-MM-DD). Default: today
            hourly_vars: List of hourly variables to fetch
        
        Returns:
            DataFrame with weather data or None if request fails
        """
        # Set default dates (last 365 days)
        if end_date is None:
            end_date = datetime.now().strftime('%Y-%m-%d')
        if start_date is None:
            start_date = (datetime.now() - timedelta(days=365)).strftime('%Y-%m-%d')
        
        # Default hourly variables
        if hourly_vars is None:
            hourly_vars = [
                'temperature_2m',
                'relative_humidity_2m',
                'weather_code',
                'wind_speed_10m',
                'precipitation',
                'cloudcover'
            ]
        
        params = {
            'latitude': latitude,
            'longitude': longitude,
            'start_date': start_date,
            'end_date': end_date,
            'hourly': ','.join(hourly_vars),
            'timezone': 'America/Chicago'
        }
        
        try:
            logger.info(f"Fetching weather data for lat={latitude}, lon={longitude}")
            response = requests.get(self.BASE_URL, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            
            # Parse the hourly data
            hourly_data = data.get('hourly', {})
            df = pd.DataFrame({
                'timestamp': pd.to_datetime(hourly_data['time']),
                'temperature_2m': hourly_data['temperature_2m'],
                'relative_humidity_2m': hourly_data['relative_humidity_2m'],
                'weather_code': hourly_data['weather_code'],
                'wind_speed_10m': hourly_data['wind_speed_10m'],
                'precipitation': hourly_data['precipitation'],
                'cloudcover': hourly_data['cloudcover'],
                'latitude': latitude,
                'longitude': longitude
            })
            
            logger.info(f"Successfully fetched {len(df)} records")
            return df
            
        except requests.exceptions.RequestException as e:
            logger.error(f"API request failed: {e}")
            return None
        except (KeyError, json.JSONDecodeError) as e:
            logger.error(f"Error parsing response: {e}")
            return None
    
    def ingest_all_locations(
        self,
        start_date: str = None,
        end_date: str = None
    ) -> pd.DataFrame:
        """
        Ingest weather data for all predefined locations.
        
        Args:
            start_date: Start date for data fetch
            end_date: End date for data fetch
        
        Returns:
            Combined DataFrame with weather data for all locations
        """
        all_data = []
        
        for city_name, location_info in self.LOCATIONS.items():
            logger.info(f"Processing {city_name}...")
            
            df = self.fetch_weather_data(
                latitude=location_info['lat'],
                longitude=location_info['lon'],
                start_date=start_date,
                end_date=end_date
            )
            
            if df is not None:
                df['city'] = city_name
                df['region'] = location_info['region']
                all_data.append(df)
                logger.info(f"✓ Successfully ingested {city_name}")
            else:
                logger.warning(f"✗ Failed to ingest {city_name}")
        
        if not all_data:
            logger.error("No data was successfully ingested")
            return pd.DataFrame()
        
        combined_df = pd.concat(all_data, ignore_index=True)
        logger.info(f"Combined data shape: {combined_df.shape}")
        
        return combined_df
    
    def save_raw_data(self, df: pd.DataFrame, filename: str = 'weather_raw.csv') -> None:
        """
        Save raw weather data to CSV.
        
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


def main():
    """Main execution function."""
    logger.info("=" * 60)
    logger.info("Starting Weather Data Ingestion Pipeline")
    logger.info("=" * 60)
    
    try:
        # Initialize ingester
        ingester = WeatherIngester(output_dir='data/raw')
        
        # Fetch data for all locations
        weather_df = ingester.ingest_all_locations()
        
        # Save raw data
        if not weather_df.empty:
            ingester.save_raw_data(weather_df)
            logger.info("Weather ingestion completed successfully")
        else:
            logger.error("No data to save")
    
    except Exception as e:
        logger.error(f"Pipeline failed: {e}", exc_info=True)
        raise


if __name__ == '__main__':
    main()
