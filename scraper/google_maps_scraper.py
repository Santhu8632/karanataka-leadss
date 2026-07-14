# scraper/google_maps_scraper.py
import requests
import json
import logging
import time

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class GoogleMapsScraper:
    def __init__(self):
        # Using free Google Places API (limited usage)
        self.api_key = None  # You can add your Google API key here
        self.base_url = "https://maps.googleapis.com/maps/api/place"
        
    def search_businesses(self, city, category, max_results=20):
        """
        Search businesses using Google Places API (if API key is available)
        """
        businesses = []
        
        if not self.api_key:
            logger.warning("Google API key not configured, using mock data")
            return self._get_mock_data(city, category, max_results)
        
        try:
            # Search for places
            search_query = f"{category} in {city}, Karnataka"
            url = f"{self.base_url}/textsearch/json"
            params = {
                'query': search_query,
                'key': self.api_key,
                'region': 'in'
            }
            
            response = requests.get(url, params=params)
            
            if response.status_code == 200:
                data = response.json()
                places = data.get('results', [])[:max_results]
                
                for place in places:
                    business = {
                        'company_name': place.get('name', 'Unknown'),
                        'address': place.get('formatted_address', f"{city}, Karnataka"),
                        'contact': place.get('formatted_phone_number', 'Not Available'),
                        'city': city,
                        'category': category,
                        'source': 'Google Maps',
                        'is_premium': False,
                        'warm_reason': None,
                        'rating': place.get('rating', 0),
                        'user_ratings_total': place.get('user_ratings_total', 0)
                    }
                    businesses.append(business)
                    
            time.sleep(1)
            
        except Exception as e:
            logger.error(f"Error searching Google Maps: {e}")
            
        return businesses
    
    def _get_mock_data(self, city, category, max_results):
        """Return mock Google Maps data"""
        mock_businesses = [
            {
                'company_name': f'Google {category} {city}',
                'address': f'MG Road, {city}, Karnataka',
                'contact': '9876543210',
                'city': city,
                'category': category,
                'source': 'Google Maps',
                'is_premium': True,
                'warm_reason': 'High Google Rating (4.5+)',
                'rating': 4.7,
                'user_ratings_total': 150
            },
            {
                'company_name': f'Search {category} {city}',
                'address': f'Commercial Street, {city}, Karnataka',
                'contact': '8765432109',
                'city': city,
                'category': category,
                'source': 'Google Maps',
                'is_premium': False,
                'warm_reason': None,
                'rating': 4.2,
                'user_ratings_total': 89
            }
        ]
        return mock_businesses[:max_results]