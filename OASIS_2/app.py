from flask import Flask, render_template, request, jsonify
import os
from utils.weather_api import get_weather_data, get_forecast_data
from utils.csv_handler import save_to_cache, get_cached_data
import json

app = Flask(__name__)

# Create necessary directories
os.makedirs('data', exist_ok=True)
os.makedirs('static/css', exist_ok=True)
os.makedirs('static/js', exist_ok=True)
os.makedirs('templates', exist_ok=True)
os.makedirs('utils', exist_ok=True)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/weather')
def get_weather():
    city = request.args.get('city', '').strip()
    units = request.args.get('units', 'metric')
    
    if not city:
        return jsonify({'error': 'City name is required'}), 400
    
    try:
        # Try to get cached data first (per unit system)
        cached_data = get_cached_data(city, units)
        if cached_data:
            weather_data = cached_data
        else:
            # Fetch from API
            weather_data = get_weather_data(city, units)
            if weather_data and 'error' not in weather_data:
                save_to_cache(weather_data)

        status_code = 200
        if weather_data and 'error' in weather_data:
            error_message = weather_data['error']
            if 'API key' in error_message:
                status_code = 401
            else:
                status_code = 502

        return jsonify(weather_data), status_code

    except Exception as e:
        return jsonify({'error': f'Failed to fetch weather data: {str(e)}'}), 500

@app.route('/forecast')
def get_forecast():
    city = request.args.get('city', '').strip()
    units = request.args.get('units', 'metric')
    
    if not city:
        return jsonify({'error': 'City name is required'}), 400
    
    try:
        forecast_data = get_forecast_data(city, units)
        status_code = 200
        if forecast_data and 'error' in forecast_data:
            error_message = forecast_data['error']
            if 'API key' in error_message:
                status_code = 401
            else:
                status_code = 502

        return jsonify(forecast_data), status_code
    
    except Exception as e:
        return jsonify({'error': f'Failed to fetch forecast data: {str(e)}'}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)