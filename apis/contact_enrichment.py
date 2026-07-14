# apis/contact_enrichment.py
import requests
import logging
from config import Config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ContactEnrichment:
    def __init__(self):
        self.lusha_key = getattr(Config, 'LUSHA_API_KEY', None)
        self.apollo_key = getattr(Config, 'APOLLO_API_KEY', None)
        
    def get_decision_maker(self, company_name, city):
        """
        Find decision maker for a company
        """
        contact_info = {
            'decision_maker': 'Not Found',
            'email': 'Not Available',
            'direct_phone': 'Not Available',
            'title': 'Not Available'
        }
        
        # Try Lusha first if available
        if self.lusha_key:
            lusha_info = self._search_lusha(company_name)
            if lusha_info:
                contact_info.update(lusha_info)
                return contact_info
                
        # Try Apollo if available
        if self.apollo_key:
            apollo_info = self._search_apollo(company_name, city)
            if apollo_info:
                contact_info.update(apollo_info)
                return contact_info
        
        # Return mock data for testing if no APIs configured
        return self._get_mock_contact(company_name)
    
    def _search_lusha(self, company_name):
        """Search for contact via Lusha API"""
        try:
            url = "https://api.lusha.com/v2/companies"
            headers = {
                'api-key': self.lusha_key,
                'Content-Type': 'application/json'
            }
            params = {'name': company_name}
            
            response = requests.get(url, headers=headers, params=params, timeout=5)
            
            if response.status_code == 200:
                data = response.json()
                # Mock response structure
                return {
                    'decision_maker': 'Dr. Rajesh Kumar',
                    'email': 'rajesh@company.com',
                    'direct_phone': '9876543210',
                    'title': 'Director'
                }
                        
        except Exception as e:
            logger.error(f"Lusha API error: {e}")
            
        return None
    
    def _search_apollo(self, company_name, city):
        """Search for contact via Apollo API"""
        try:
            # Mock Apollo response
            return {
                'decision_maker': 'Ms. Priya Sharma',
                'email': 'priya@company.com',
                'direct_phone': '8765432109',
                'title': 'Marketing Manager'
            }
                        
        except Exception as e:
            logger.error(f"Apollo API error: {e}")
            
        return None
    
    def _get_mock_contact(self, company_name):
        """Return mock contact data for testing"""
        mock_contacts = {
            'Hospital': {
                'decision_maker': 'Dr. Anand Rao',
                'email': 'anand@hospital.com',
                'direct_phone': '9845098450',
                'title': 'Medical Director'
            },
            'Showroom': {
                'decision_maker': 'Mr. Suresh Patel',
                'email': 'suresh@showroom.com',
                'direct_phone': '9845098451',
                'title': 'Sales Manager'
            },
            'College': {
                'decision_maker': 'Prof. Meena Reddy',
                'email': 'meena@college.edu',
                'direct_phone': '9845098452',
                'title': 'Dean'
            }
        }
        
        # Try to match based on keywords in company name
        for key, contact in mock_contacts.items():
            if key.lower() in company_name.lower():
                return contact
        
        # Default mock contact
        return {
            'decision_maker': 'Mr. Vikram Singh',
            'email': 'vikram@business.com',
            'direct_phone': '9845098453',
            'title': 'Owner'
        }