# scraper/justdial_scraper.py
import requests
from bs4 import BeautifulSoup
import re
import time
import logging
import json
from fake_useragent import UserAgent

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class JustdialScraper:
    def __init__(self):
        self.ua = UserAgent()
        self.session = requests.Session()
        
    def search_businesses(self, city, category, max_results=30):
        """
        Search for businesses on Justdial with improved selectors
        """
        businesses = []
        try:
            # Format city and category for URL
            city_formatted = city.lower().replace(' ', '-')
            category_formatted = category.lower().replace(' ', '-')
            
            # Try multiple URL formats
            urls = [
                f"https://www.justdial.com/{city_formatted}/{category_formatted}",
                f"https://www.justdial.com/{city_formatted}/{category_formatted.replace('&', 'and')}",
                f"https://www.justdial.com/{city_formatted}/{category_formatted}/page-1"
            ]
            
            for search_url in urls:
                try:
                    logger.info(f"Searching Justdial: {search_url}")
                    
                    headers = {
                        'User-Agent': self.ua.random,
                        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                        'Accept-Language': 'en-US,en;q=0.9',
                        'Accept-Encoding': 'gzip, deflate, br',
                        'Connection': 'keep-alive',
                        'Upgrade-Insecure-Requests': '1'
                    }
                    
                    response = self.session.get(search_url, headers=headers, timeout=15)
                    
                    if response.status_code == 200:
                        soup = BeautifulSoup(response.content, 'html.parser')
                        
                        # Try different selectors for business listings
                        listings = self._find_listings(soup)
                        
                        if listings:
                            logger.info(f"Found {len(listings)} listings on Justdial")
                            for listing in listings[:max_results]:
                                try:
                                    business = self._extract_business_data(listing, city, category)
                                    if business:
                                        businesses.append(business)
                                except Exception as e:
                                    continue
                            
                            if businesses:
                                break  # Stop if we found businesses
                    
                    time.sleep(2)
                    
                except Exception as e:
                    logger.error(f"Error with URL {search_url}: {e}")
                    continue
            
            # If no businesses found, use mock data for demo
            if not businesses:
                logger.warning("No businesses found, using demo data")
                businesses = self._get_demo_data(city, category, max_results)
            
        except Exception as e:
            logger.error(f"Error searching Justdial: {e}")
            businesses = self._get_demo_data(city, category, max_results)
            
        return businesses
    
    def _find_listings(self, soup):
        """Find business listings with multiple selectors"""
        listings = []
        
        # Try different selectors
        selectors = [
            ('div', 'class_', 'col-sm-5 col-xs-8 store-details'),
            ('li', 'class_', 'cntanr'),
            ('div', 'class_', 'store-card'),
            ('div', 'class_', 'result-box'),
            ('div', 'class_', 'listing-card'),
            ('div', 'class_', 'business-listing'),
            ('div', 'class_', 'col-md-12 col-sm-12 store-details')
        ]
        
        for tag, attr, value in selectors:
            if attr == 'class_':
                found = soup.find_all(tag, class_=value)
            elif attr == 'id':
                found = soup.find_all(tag, id=value)
            else:
                found = soup.find_all(tag)
            
            if found:
                listings.extend(found)
                break
        
        # If still no listings, try finding any div with business-like content
        if not listings:
            for div in soup.find_all('div'):
                if div.get('class'):
                    classes = ' '.join(div.get('class', []))
                    if any(keyword in classes.lower() for keyword in ['store', 'business', 'listing', 'result']):
                        listings.append(div)
        
        return listings
    
    def _extract_business_data(self, listing, city, category):
        """Extract business data with improved parsing"""
        try:
            # Try multiple ways to get name
            name = "Unknown"
            name_selectors = [
                ('span', 'class_', 'lng_cont_name'),
                ('a', 'class_', 'store-name'),
                ('h3', 'class_', 'store-name'),
                ('span', 'class_', 'business-name'),
                ('h2', 'class_', 'title')
            ]
            
            for tag, attr, value in name_selectors:
                elem = listing.find(tag, **{attr: value}) if attr else listing.find(tag)
                if elem:
                    name = elem.text.strip()
                    if name and name != "Unknown":
                        break
            
            # Try multiple ways to get address
            address = f"{city}, Karnataka"
            addr_selectors = [
                ('span', 'class_', 'cont_fl_addr'),
                ('p', 'class_', 'address'),
                ('div', 'class_', 'address'),
                ('span', 'class_', 'addr')
            ]
            
            for tag, attr, value in addr_selectors:
                elem = listing.find(tag, **{attr: value}) if attr else listing.find(tag)
                if elem:
                    address = elem.text.strip()
                    if address and len(address) > 5:
                        break
            
            # Get contact
            contact = "Not Available"
            contact_elem = listing.find('p', class_='contact-info')
            if contact_elem:
                contact_numbers = re.findall(r'\d{10}', contact_elem.text)
                if contact_numbers:
                    contact = contact_numbers[0]
            
            # Check for premium
            is_premium = False
            premium_selectors = ['premium-logo', 'verified', 'premium', 'trusted']
            for selector in premium_selectors:
                if listing.find('span', class_=selector) or listing.find('div', class_=selector):
                    is_premium = True
                    break
            
            return {
                'company_name': name,
                'address': address,
                'contact': contact,
                'city': city,
                'category': category,
                'source': 'Justdial',
                'is_premium': is_premium,
                'warm_reason': 'Premium Justdial Listing' if is_premium else None
            }
            
        except Exception as e:
            logger.error(f"Error extracting data: {e}")
            return None
    
    def _get_demo_data(self, city, category, max_results):
        """Return demo data for testing"""
        demo_businesses = []
        
        # Common business names by category
        demo_data = {
            'Hospital & Medical': [
                {'name': 'Apollo Hospital', 'premium': True},
                {'name': 'Manipal Hospital', 'premium': True},
                {'name': 'Fortis Hospital', 'premium': False},
                {'name': 'Columbia Asia Hospital', 'premium': True},
                {'name': 'Narayana Health', 'premium': False}
            ],
            'Motorcycle Showroom': [
                {'name': 'Honda Motorcycles', 'premium': True},
                {'name': 'Hero Showroom', 'premium': False},
                {'name': 'Bajaj Auto', 'premium': True},
                {'name': 'TVS Motors', 'premium': False},
                {'name': 'Royal Enfield', 'premium': True}
            ],
            'College & School': [
                {'name': 'Christ University', 'premium': True},
                {'name': 'RV College of Engineering', 'premium': False},
                {'name': 'St. Joseph\'s College', 'premium': True},
                {'name': 'Mallya Aditi International School', 'premium': False},
                {'name': 'National Public School', 'premium': True}
            ],
            'Retail Store': [
                {'name': 'Reliance Retail', 'premium': True},
                {'name': 'Spar Hypermarket', 'premium': False},
                {'name': 'More Retail', 'premium': True},
                {'name': 'D-Mart', 'premium': False},
                {'name': 'Star Bazaar', 'premium': True}
            ],
            'Corporate Agency': [
                {'name': 'Infosys', 'premium': True},
                {'name': 'Wipro', 'premium': False},
                {'name': 'TCS', 'premium': True},
                {'name': 'Accenture', 'premium': False},
                {'name': 'Capgemini', 'premium': True}
            ],
            'Real Estate & Builders': [
                {'name': 'Prestige Group', 'premium': True},
                {'name': 'Brigade Group', 'premium': False},
                {'name': 'Sobha Developers', 'premium': True},
                {'name': 'Godrej Properties', 'premium': False},
                {'name': 'Puravankara', 'premium': True}
            ],
            'Jewelry Store': [
                {'name': 'Tanishq', 'premium': True},
                {'name': 'Joy Alukkas', 'premium': False},
                {'name': 'Malabar Gold', 'premium': True},
                {'name': 'Bhima Jewellers', 'premium': False},
                {'name': 'Abaran Jewellers', 'premium': True}
            ]
        }
        
        # Get demo data for category or use default
        businesses = demo_data.get(category, [
            {'name': f'Sample Business {i+1}', 'premium': i % 2 == 0}
            for i in range(5)
        ])
        
        for biz in businesses[:max_results]:
            demo_businesses.append({
                'company_name': f"{biz['name']} {city}",
                'address': f"Main Road, {city}, Karnataka",
                'contact': f"98{str(1000000000 + len(demo_businesses))[:10]}",
                'city': city,
                'category': category,
                'source': 'Justdial (Demo)',
                'is_premium': biz.get('premium', False),
                'warm_reason': 'Premium Justdial Listing' if biz.get('premium', False) else None
            })
        
        return demo_businesses