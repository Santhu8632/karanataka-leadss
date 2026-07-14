# scraper/indiamart_scraper.py
import requests
from bs4 import BeautifulSoup
import time
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class IndiaMartScraper:
    def __init__(self):
        self.base_url = "https://www.indiamart.com"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
    
    def search_businesses(self, city, category, max_results=20):
        """
        Search for businesses on IndiaMart
        """
        businesses = []
        try:
            search_url = f"{self.base_url}/search/{category.replace(' ', '+')}?city={city}"
            
            logger.info(f"Searching IndiaMart: {search_url}")
            
            response = requests.get(search_url, headers=self.headers, timeout=10)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Try different selectors
                listings = soup.find_all('div', class_='seller_detail')
                if not listings:
                    listings = soup.find_all('div', class_='card')
                if not listings:
                    listings = soup.find_all('div', class_='listing-box')
                
                for listing in listings[:max_results]:
                    try:
                        business = self._extract_business_data(listing, city, category)
                        if business:
                            businesses.append(business)
                    except Exception as e:
                        continue
                        
            time.sleep(1)
            
        except Exception as e:
            logger.error(f"Error searching IndiaMart: {e}")
            
        return businesses
    
    def _extract_business_data(self, listing, city, category):
        """
        Extract business data from IndiaMart
        """
        try:
            # Try different selectors for name
            name_elem = listing.find('span', class_='seller_name')
            if not name_elem:
                name_elem = listing.find('h3', class_='seller-name')
            if not name_elem:
                name_elem = listing.find('a', class_='company-name')
            
            name = name_elem.text.strip() if name_elem else "Unknown"
            
            # Check for premium/verified
            premium_tag = listing.find('span', class_='verification')
            if not premium_tag:
                premium_tag = listing.find('span', class_='verified')
            
            is_premium = bool(premium_tag)
            
            return {
                'company_name': name,
                'address': f"{city}, Karnataka",
                'contact': "Not Available",
                'city': city,
                'category': category,
                'source': 'IndiaMart',
                'is_premium': is_premium,
                'warm_reason': 'Premium IndiaMart Listing' if is_premium else None
            }
            
        except Exception as e:
            return None