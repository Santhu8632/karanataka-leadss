# apis/meta_api.py
import requests
import logging
from config import Config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MetaAdAPI:
    def __init__(self):
        self.access_token = getattr(Config, 'META_ACCESS_TOKEN', None)
        self.base_url = "https://graph.facebook.com/v18.0"
        
    def get_active_advertisers(self, search_term, max_results=15):
        """
        Search for active advertisers on Facebook/Instagram
        """
        advertisers = []
        
        # If no token, return mock data for testing
        if not self.access_token:
            logger.warning("META_ACCESS_TOKEN not configured. Using mock data.")
            return self._get_mock_data(search_term, max_results)
        
        try:
            url = f"{self.base_url}/ads_archive"
            params = {
                'search_terms': search_term,
                'ad_reached_countries': ['IN'],
                'ad_active_status': 'ACTIVE',
                'fields': 'page_name,ad_snapshot_url,publisher_platforms',
                'access_token': self.access_token,
                'limit': max_results
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                ads = data.get('data', [])
                
                for ad in ads:
                    if self._is_in_karnataka(ad.get('page_name', '')):
                        advertiser = {
                            'company_name': ad.get('page_name', 'Unknown'),
                            'source': 'Meta Ad Library',
                            'is_active_advertiser': True,
                            'warm_reason': 'Active Facebook/Instagram Advertising',
                            'ad_url': ad.get('ad_snapshot_url', ''),
                            'platform': ad.get('publisher_platforms', ['Facebook'])[0] if ad.get('publisher_platforms') else 'Facebook'
                        }
                        advertisers.append(advertiser)
                        
        except Exception as e:
            logger.error(f"Error fetching Meta ads: {e}")
            # Return mock data on error
            return self._get_mock_data(search_term, max_results)
            
        return advertisers
    
    def _is_in_karnataka(self, page_name):
        """Check if business is likely in Karnataka"""
        karnataka_keywords = ['Bangalore', 'Bengaluru', 'Mysore', 'Mysuru', 'Hubli', 'Dharwad', 
                             'Belgaum', 'Belagavi', 'Kalaburagi', 'Gulbarga', 'Mangalore', 'Karnataka']
        return any(keyword.lower() in page_name.lower() for keyword in karnataka_keywords)
    
    def _get_mock_data(self, search_term, max_results):
        """Return mock data for testing"""
        mock_businesses = [
            {
                'company_name': f'Apollo {search_term} Bangalore',
                'source': 'Meta Ad Library',
                'is_active_advertiser': True,
                'warm_reason': 'Active Facebook/Instagram Advertising',
                'platform': 'Facebook'
            },
            {
                'company_name': f'Manipal {search_term} Mysore',
                'source': 'Meta Ad Library',
                'is_active_advertiser': True,
                'warm_reason': 'Active Facebook/Instagram Advertising',
                'platform': 'Instagram'
            },
            {
                'company_name': f'Narayana {search_term} Hubli',
                'source': 'Meta Ad Library',
                'is_active_advertiser': True,
                'warm_reason': 'Active Facebook/Instagram Advertising',
                'platform': 'Facebook'
            }
        ]
        return mock_businesses[:max_results]