import os
import requests
from dotenv import load_dotenv

load_dotenv()


class WeatherAPI:
    def __init__(self):
        self.base_url = "https://api.openweathermap.org/data/2.5"
        self.api_key = self._resolve_api_key()

    def _resolve_api_key(self):
        """Fetch the API key from the environment and validate it."""
        api_key = os.getenv('OPENWEATHER_API_KEY', '').strip()
        if not api_key or api_key.lower() == 'your_api_key_here':
            return None
        return api_key

    def _missing_key_error(self):
        return {
            'error': (
                'OpenWeather API key is not configured. '
                'Set the OPENWEATHER_API_KEY environment variable or add it to a .env file.'
            )
        }
    
    def get_weather(self, city, units='metric'):
        """Get current weather data for a city"""
        try:
            if not self.api_key:
                return self._missing_key_error()

            url = f"{self.base_url}/weather"
            params = {
                'q': city,
                'units': units,
                'appid': self.api_key
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            return {
                'city': data['name'],
                'country': data['sys']['country'],
                'temperature': round(data['main']['temp']),
                'feels_like': round(data['main']['feels_like']),
                'humidity': data['main']['humidity'],
                'pressure': data['main']['pressure'],
                'wind_speed': data['wind']['speed'],
                'wind_direction': self.get_wind_direction(data['wind'].get('deg', 0)),
                'description': data['weather'][0]['description'].title(),
                'icon': data['weather'][0]['icon'],
                'visibility': data.get('visibility', 0),
                'units': units
            }
            
        except requests.exceptions.HTTPError as e:
            if e.response is not None and e.response.status_code == 401:
                return {'error': 'Invalid OpenWeather API key. Please verify your credentials.'}
            return {'error': f'API request failed: {str(e)}'}
        except requests.exceptions.RequestException as e:
            return {'error': f'API request failed: {str(e)}'}
        except KeyError as e:
            return {'error': f'Invalid API response: {str(e)}'}
        except Exception as e:
            return {'error': f'Unexpected error: {str(e)}'}
    
    def get_forecast(self, city, units='metric'):
        """Get 5-day forecast data for a city"""
        try:
            if not self.api_key:
                return self._missing_key_error()

            url = f"{self.base_url}/forecast"
            params = {
                'q': city,
                'units': units,
                'appid': self.api_key
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            forecast_list = []
            
            # Get forecast for every 24 hours (8 data points per day, so every 8th)
            for i in range(0, min(40, len(data['list'])), 8):
                item = data['list'][i]
                forecast_list.append({
                    'date': item['dt_txt'],
                    'temperature': round(item['main']['temp']),
                    'humidity': item['main']['humidity'],
                    'wind_speed': item['wind']['speed'],
                    'description': item['weather'][0]['description'].title(),
                    'icon': item['weather'][0]['icon']
                })
            
            return {
                'city': data['city']['name'],
                'country': data['city']['country'],
                'forecast': forecast_list,
                'units': units
            }
            
        except requests.exceptions.HTTPError as e:
            if e.response is not None and e.response.status_code == 401:
                return {'error': 'Invalid OpenWeather API key. Please verify your credentials.'}
            return {'error': f'Failed to fetch forecast: {str(e)}'}
        except requests.exceptions.RequestException as e:
            return {'error': f'Failed to fetch forecast: {str(e)}'}
        except Exception as e:
            return {'error': f'Failed to fetch forecast: {str(e)}'}
    
    def get_wind_direction(self, degrees):
        """Convert wind degrees to direction"""
        if degrees is None:
            return "N/A"
        
        directions = ['N', 'NNE', 'NE', 'ENE', 'E', 'ESE', 'SE', 'SSE', 
                     'S', 'SSW', 'SW', 'WSW', 'W', 'WNW', 'NW', 'NNW']
        index = round(degrees / 22.5) % 16
        return directions[index]

# Create global instance
weather_api = WeatherAPI()

def get_weather_data(city, units='metric'):
    return weather_api.get_weather(city, units)

def get_forecast_data(city, units='metric'):
    return weather_api.get_forecast(city, units)