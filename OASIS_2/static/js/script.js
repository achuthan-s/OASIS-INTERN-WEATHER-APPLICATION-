class WeatherApp {
    constructor() {
        this.currentUnits = 'metric';
        this.init();
    }

    init() {
        this.bindEvents();
        this.loadFromCache();
    }

    bindEvents() {
        // Search button click
        document.getElementById('searchBtn').addEventListener('click', () => {
            this.searchWeather();
        });

        // Enter key in search input
        document.getElementById('cityInput').addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                this.searchWeather();
            }
        });

        // Unit toggle
        document.getElementById('unitToggle').addEventListener('change', (e) => {
            this.currentUnits = e.target.checked ? 'imperial' : 'metric';
            const currentCity = document.getElementById('cityName').textContent;
            if (currentCity && currentCity !== 'City Name') {
                this.searchWeather(currentCity);
            }
        });
    }

    async searchWeather(city = null) {
        const cityInput = document.getElementById('cityInput');
        const cityName = city || cityInput.value.trim();

        if (!cityName) {
            this.showError('Please enter a city name');
            return;
        }

        this.showLoading();
        this.hideError();
        this.hideWeather();

        try {
            const [currentWeather, forecast] = await Promise.all([
                this.fetchWeather(cityName),
                this.fetchForecast(cityName)
            ]);

            if (currentWeather.error) {
                this.showError(currentWeather.error);
                return;
            }

            this.displayCurrentWeather(currentWeather);
            
            if (forecast && !forecast.error) {
                this.displayForecast(forecast);
            }

            this.saveToCache(cityName, currentWeather, forecast);
            
        } catch (error) {
            this.showError('Failed to fetch weather data. Please try again.');
            console.error('Search error:', error);
        } finally {
            this.hideLoading();
        }
    }

    async fetchWeather(city) {
        const response = await fetch(`/weather?city=${encodeURIComponent(city)}&units=${this.currentUnits}`);
        const data = await response.json();
        if (!response.ok) {
            return { error: data.error || 'Failed to fetch current weather.' };
        }
        return data;
    }

    async fetchForecast(city) {
        const response = await fetch(`/forecast?city=${encodeURIComponent(city)}&units=${this.currentUnits}`);
        const data = await response.json();
        if (!response.ok) {
            return { error: data.error || 'Failed to fetch forecast.' };
        }
        return data;
    }

    displayCurrentWeather(data) {
        const unitSymbol = this.currentUnits === 'metric' ? '°C' : '°F';
        const speedUnit = this.currentUnits === 'metric' ? 'm/s' : 'mph';
        const visibilityUnit = this.currentUnits === 'metric' ? 'km' : 'miles';

        document.getElementById('cityName').textContent = `${data.city}, ${data.country}`;
        document.getElementById('temperature').textContent = `${data.temperature}${unitSymbol}`;
        document.getElementById('weatherDesc').textContent = data.description;
        document.getElementById('feelsLike').textContent = `${data.feels_like}${unitSymbol}`;
        document.getElementById('humidity').textContent = `${data.humidity}%`;
        document.getElementById('windSpeed').textContent = `${data.wind_speed} ${speedUnit}`;
        document.getElementById('pressure').textContent = `${data.pressure} hPa`;
        document.getElementById('visibility').textContent = `${(data.visibility / 1000).toFixed(1)} ${visibilityUnit}`;
        document.getElementById('windDirection').textContent = data.wind_direction;

        // Weather icon
        const iconUrl = `https://openweathermap.org/img/wn/${data.icon}@2x.png`;
        document.getElementById('weatherIcon').src = iconUrl;
        document.getElementById('weatherIcon').alt = data.description;

        this.showWeather();
    }

    displayForecast(data) {
        const container = document.getElementById('forecastContainer');
        const unitSymbol = this.currentUnits === 'metric' ? '°C' : '°F';
        
        container.innerHTML = '';

        data.forecast.forEach(day => {
            const date = new Date(day.date);
            const dayElement = document.createElement('div');
            dayElement.className = 'forecast-item';
            
            dayElement.innerHTML = `
                <div class="forecast-date">${this.formatDate(date)}</div>
                <img src="https://openweathermap.org/img/wn/${day.icon}.png" 
                     alt="${day.description}" class="forecast-icon">
                <div class="forecast-temp">${day.temperature}${unitSymbol}</div>
                <div class="forecast-desc">${day.description}</div>
                <div class="forecast-details">
                    💧 ${day.humidity}% | 🌬️ ${day.wind_speed} m/s
                </div>
            `;
            
            container.appendChild(dayElement);
        });

        document.getElementById('forecastSection').classList.remove('hidden');
    }

    formatDate(date) {
        return date.toLocaleDateString('en-US', { 
            weekday: 'short', 
            month: 'short', 
            day: 'numeric' 
        });
    }

    showLoading() {
        document.getElementById('loading').classList.remove('hidden');
    }

    hideLoading() {
        document.getElementById('loading').classList.add('hidden');
    }

    showError(message) {
        const errorElement = document.getElementById('errorMessage');
        errorElement.textContent = message;
        errorElement.classList.remove('hidden');
    }

    hideError() {
        document.getElementById('errorMessage').classList.add('hidden');
    }

    showWeather() {
        document.getElementById('currentWeather').classList.remove('hidden');
    }

    hideWeather() {
        document.getElementById('currentWeather').classList.add('hidden');
        document.getElementById('forecastSection').classList.add('hidden');
    }

    saveToCache(city, currentWeather, forecast) {
        const cache = {
            city,
            currentWeather,
            forecast,
            timestamp: new Date().getTime(),
            units: this.currentUnits
        };
        localStorage.setItem('weatherCache', JSON.stringify(cache));
    }

    loadFromCache() {
        const cache = localStorage.getItem('weatherCache');
        if (cache) {
            try {
                const { city, currentWeather, forecast, units, timestamp } = JSON.parse(cache);
                
                // Use cache if it's less than 10 minutes old
                if (Date.now() - timestamp < 10 * 60 * 1000) {
                    this.currentUnits = units;
                    document.getElementById('unitToggle').checked = units === 'imperial';
                    document.getElementById('cityInput').value = city;
                    this.displayCurrentWeather(currentWeather);
                    
                    if (forecast && !forecast.error) {
                        this.displayForecast(forecast);
                    }
                    
                    this.showWeather();
                }
            } catch (error) {
                console.error('Error loading cache:', error);
            }
        }
    }
}

// Initialize the app when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new WeatherApp();
});