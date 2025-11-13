import os
import pandas as pd
from datetime import datetime

CACHE_FILE = 'data/weather_cache.csv'
CACHE_COLUMNS = [
    'city', 'country', 'temperature', 'feels_like', 'humidity',
    'pressure', 'wind_speed', 'wind_direction', 'description',
    'icon', 'visibility', 'units', 'timestamp'
]


def init_cache():
    """Initialize cache file with proper columns if it doesn't exist"""
    if not os.path.exists(CACHE_FILE):
        df = pd.DataFrame(columns=CACHE_COLUMNS)
        df.to_csv(CACHE_FILE, index=False)


def _ensure_columns(df):
    """Ensure dataframe includes all expected columns."""
    for column in CACHE_COLUMNS:
        if column not in df.columns:
            df[column] = pd.Series(dtype='object')
    return df[CACHE_COLUMNS]


def save_to_cache(weather_data):
    """Save weather data to cache"""
    if 'error' in weather_data:
        return

    init_cache()

    # Read existing cache
    try:
        df = pd.read_csv(CACHE_FILE)
        df = _ensure_columns(df)
    except Exception:
        df = pd.DataFrame(columns=CACHE_COLUMNS)

    # Ensure units column exists for backward compatibility
    if 'units' not in df.columns:
        df['units'] = 'metric'

    # Remove old entries for same city and units
    df = df[~((df['city'] == weather_data['city']) & (df['units'] == weather_data['units']))]

    # Add new entry
    new_row = {
        'city': weather_data['city'],
        'country': weather_data['country'],
        'temperature': weather_data['temperature'],
        'feels_like': weather_data['feels_like'],
        'humidity': weather_data['humidity'],
        'pressure': weather_data['pressure'],
        'wind_speed': weather_data['wind_speed'],
        'wind_direction': weather_data['wind_direction'],
        'description': weather_data['description'],
        'icon': weather_data['icon'],
        'visibility': weather_data['visibility'],
        'units': weather_data['units'],
        'timestamp': datetime.now().isoformat()
    }

    df = pd.concat([df, pd.DataFrame([new_row], columns=CACHE_COLUMNS)], ignore_index=True)

    # Keep only last 50 entries
    if len(df) > 50:
        df = df.tail(50)

    df.to_csv(CACHE_FILE, index=False)


def get_cached_data(city, units='metric'):
    """Get cached weather data for a city and unit system"""
    if not os.path.exists(CACHE_FILE):
        return None

    try:
        df = pd.read_csv(CACHE_FILE)
        if df.empty:
            return None

        df = _ensure_columns(df)

        if 'units' not in df.columns:
            df['units'] = 'metric'

        cached = df[
            (df['city'].str.lower() == city.lower()) &
            (df['units'].str.lower() == units.lower())
        ]

        if not cached.empty:
            # Get the most recent entry
            latest = cached.iloc[-1].to_dict()

            # Convert numeric fields
            numeric_fields = ['temperature', 'feels_like', 'humidity', 'pressure', 'wind_speed', 'visibility']
            for field in numeric_fields:
                if field in latest and pd.notna(latest[field]):
                    latest[field] = float(latest[field])

            return latest

    except Exception as e:
        print(f"Error reading cache: {e}")

    return None