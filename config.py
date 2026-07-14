import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-key-12345')
    META_ACCESS_TOKEN = os.getenv('META_ACCESS_TOKEN')
    LUSHA_API_KEY = os.getenv('LUSHA_API_KEY')
    APOLLO_API_KEY = os.getenv('APOLLO_API_KEY')
    
    # Karnataka Districts
    KARNATAKA_DISTRICTS = [
        'Bengaluru Urban', 'Bengaluru Rural', 'Mysuru', 'Hubballi-Dharwad',
        'Belagavi', 'Kalaburagi', 'Dakshina Kannada', 'Udupi', 'Tumakuru',
        'Ballari', 'Vijayapura', 'Shivamogga', 'Raichur', 'Chitradurga',
        'Hassan', 'Mandya', 'Kolar', 'Gadag', 'Haveri', 'Bidar',
        'Koppal', 'Bagalkot', 'Chikkamagaluru', 'Yadgir', 'Kodagu',
        'Chamarajanagar', 'Davanagere', 'Uttara Kannada', 'Ramanagara',
        'Chikkaballapura'
    ]
    
    BUSINESS_TYPES = [
        'Hospital & Medical', 'Motorcycle Showroom', 'College & School',
        'Retail Store', 'Corporate Agency', 'Real Estate & Builders',
        'Jewelry Store', 'Restaurant & Cafe', 'Petrol Pump',
        'Scanning Center', 'Pharmacy', 'Startup', 'Small Business'
    ]