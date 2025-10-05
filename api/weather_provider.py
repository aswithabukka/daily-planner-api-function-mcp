"""
Weather provider using Open-Meteo API (no API key required)
"""
import requests
from typing import Dict, Optional

class WeatherProvider:
    """Simple weather provider using Open-Meteo API"""
    
    # Major cities coordinates for quick lookup
    CITY_COORDS = {
        'boston': (42.3601, -71.0589),
        'new york': (40.7128, -74.0060),
        'nyc': (40.7128, -74.0060),
        'san francisco': (37.7749, -122.4194),
        'los angeles': (34.0522, -118.2437),
        'chicago': (41.8781, -87.6298),
        'seattle': (47.6062, -122.3321),
        'miami': (25.7617, -80.1918),
        'london': (51.5074, -0.1278),
        'paris': (48.8566, 2.3522),
        'tokyo': (35.6762, 139.6503),
    }
    
    @staticmethod
    def get_weather(city: str) -> Dict:
        """
        Get current weather for a city
        
        Args:
            city: City name or "lat,lon" format
            
        Returns:
            Dictionary with weather data
        """
        try:
            # Check if it's lat,lon format
            if ',' in city:
                parts = city.split(',')
                lat, lon = float(parts[0].strip()), float(parts[1].strip())
            else:
                # Look up city coordinates
                city_lower = city.lower()
                if city_lower not in WeatherProvider.CITY_COORDS:
                    return {
                        'error': f'City "{city}" not found. Try: {", ".join(list(WeatherProvider.CITY_COORDS.keys())[:5])}... or use "lat,lon" format'
                    }
                lat, lon = WeatherProvider.CITY_COORDS[city_lower]
            
            # Call Open-Meteo API
            url = 'https://api.open-meteo.com/v1/forecast'
            params = {
                'latitude': lat,
                'longitude': lon,
                'current': 'temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m',
                'temperature_unit': 'fahrenheit',
                'wind_speed_unit': 'mph'
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            current = data.get('current', {})
            weather_code = current.get('weather_code', 0)
            
            return {
                'city': city,
                'temperature': f"{current.get('temperature_2m', 'N/A')}°F",
                'humidity': f"{current.get('relative_humidity_2m', 'N/A')}%",
                'wind_speed': f"{current.get('wind_speed_10m', 'N/A')} mph",
                'condition': WeatherProvider._weather_code_to_text(weather_code),
                'timestamp': current.get('time', 'N/A')
            }
            
        except requests.RequestException as e:
            return {'error': f'Failed to fetch weather: {str(e)}'}
        except (ValueError, KeyError) as e:
            return {'error': f'Invalid response format: {str(e)}'}
    
    @staticmethod
    def _weather_code_to_text(code: int) -> str:
        """Convert WMO weather code to readable text"""
        weather_codes = {
            0: 'Clear sky',
            1: 'Mainly clear',
            2: 'Partly cloudy',
            3: 'Overcast',
            45: 'Foggy',
            48: 'Depositing rime fog',
            51: 'Light drizzle',
            53: 'Moderate drizzle',
            55: 'Dense drizzle',
            61: 'Slight rain',
            63: 'Moderate rain',
            65: 'Heavy rain',
            71: 'Slight snow',
            73: 'Moderate snow',
            75: 'Heavy snow',
            77: 'Snow grains',
            80: 'Slight rain showers',
            81: 'Moderate rain showers',
            82: 'Violent rain showers',
            85: 'Slight snow showers',
            86: 'Heavy snow showers',
            95: 'Thunderstorm',
            96: 'Thunderstorm with slight hail',
            99: 'Thunderstorm with heavy hail'
        }
        return weather_codes.get(code, 'Unknown')
