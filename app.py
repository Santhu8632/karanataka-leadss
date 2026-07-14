# app.py - Updated version
from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS
import pandas as pd
import json
import io
import logging
from datetime import datetime
import time

from config import Config
from scraper.justdial_scraper import JustdialScraper
from scraper.indiamart_scraper import IndiaMartScraper
from scraper.google_maps_scraper import GoogleMapsScraper
from apis.meta_api import MetaAdAPI
from apis.contact_enrichment import ContactEnrichment
from analyzer.warm_lead_filter import WarmLeadFilter

app = Flask(__name__)
app.config.from_object(Config)
CORS(app)

# Initialize components
justdial_scraper = JustdialScraper()
indiamart_scraper = IndiaMartScraper()
google_maps_scraper = GoogleMapsScraper()
meta_api = MetaAdAPI()
contact_enrichment = ContactEnrichment()
warm_filter = WarmLeadFilter()

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@app.route('/')
def index():
    """Home page with search form"""
    return render_template('index.html', 
                         districts=Config.KARNATAKA_DISTRICTS,
                         business_types=Config.BUSINESS_TYPES)

@app.route('/search', methods=['POST'])
def search_leads():
    """Search and generate leads"""
    try:
        data = request.json
        district = data.get('district', 'Bengaluru Urban')
        business_type = data.get('business_type', 'Hospital & Medical')
        include_meta = data.get('include_meta', True)
        
        logger.info(f"Searching for {business_type} in {district}")
        
        all_businesses = []
        
        # Try multiple data sources
        sources = [
            ('Justdial', lambda: justdial_scraper.search_businesses(district, business_type, max_results=20)),
            ('Google Maps', lambda: google_maps_scraper.search_businesses(district, business_type, max_results=15)),
            ('IndiaMart', lambda: indiamart_scraper.search_businesses(district, business_type, max_results=10))
        ]
        
        for source_name, scrape_func in sources:
            try:
                logger.info(f"Scraping {source_name}...")
                businesses = scrape_func()
                if businesses:
                    logger.info(f"Found {len(businesses)} businesses from {source_name}")
                    all_businesses.extend(businesses)
                time.sleep(1)  # Rate limiting between sources
            except Exception as e:
                logger.error(f"Error with {source_name}: {e}")
                continue
        
        # Get Meta advertisers
        if include_meta:
            logger.info("Fetching Meta advertisers...")
            meta_businesses = meta_api.get_active_advertisers(
                search_term=business_type,
                max_results=10
            )
            if meta_businesses:
                all_businesses.extend(meta_businesses)
        
        # If no businesses found, use comprehensive demo data
        if not all_businesses:
            logger.warning("No businesses found from any source. Using demo data.")
            all_businesses = generate_demo_data(district, business_type)
        
        # Remove duplicates based on company name
        seen_names = set()
        unique_businesses = []
        for biz in all_businesses:
            name = biz.get('company_name', '').lower().strip()
            if name and name not in seen_names:
                seen_names.add(name)
                unique_businesses.append(biz)
        
        # Enrich with decision maker info
        logger.info("Enriching with decision maker info...")
        for business in unique_businesses:
            if business.get('company_name'):
                contact_info = contact_enrichment.get_decision_maker(
                    company_name=business['company_name'],
                    city=district
                )
                business.update(contact_info)
        
        # Filter warm leads
        logger.info("Filtering warm leads...")
        warm_leads = warm_filter.filter_warm_leads(unique_businesses)
        
        # Generate summary
        summary = warm_filter.generate_lead_summary(unique_businesses)
        
        # Sort by warm score (highest first)
        warm_leads.sort(key=lambda x: x.get('warm_score', 0), reverse=True)
        
        return jsonify({
            'success': True,
            'leads': warm_leads[:50],
            'summary': summary,
            'total_found': len(unique_businesses)
        })
        
    except Exception as e:
        logger.error(f"Error in search: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/export', methods=['POST'])
def export_leads():
    """Export leads to CSV"""
    try:
        data = request.json
        leads = data.get('leads', [])
        
        if not leads:
            return jsonify({'error': 'No data to export'}), 400
        
        # Prepare data for CSV
        export_data = []
        for lead in leads:
            export_data.append({
                'Company Name': lead.get('company_name', 'Unknown'),
                'Address': lead.get('address', 'Not Available'),
                'Contact': lead.get('contact', 'Not Available'),
                'Decision Maker': lead.get('decision_maker', 'Not Found'),
                'Decision Maker Title': lead.get('title', 'Not Available'),
                'Email': lead.get('email', 'Not Available'),
                'Direct Phone': lead.get('direct_phone', 'Not Available'),
                'Source': lead.get('source', 'Unknown'),
                'Lead Status': lead.get('lead_status', 'Unknown'),
                'Warm Reasons': ', '.join(lead.get('warm_reasons', [])),
                'Warm Score': lead.get('warm_score', 0)
            })
        
        # Create DataFrame
        df = pd.DataFrame(export_data)
        
        # Create CSV
        output = io.StringIO()
        df.to_csv(output, index=False)
        output.seek(0)
        
        # Send file
        return send_file(
            io.BytesIO(output.getvalue().encode('utf-8')),
            mimetype='text/csv',
            as_attachment=True,
            download_name=f'karnataka_leads_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
        )
        
    except Exception as e:
        logger.error(f"Error exporting leads: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/districts')
def get_districts():
    """Get all Karnataka districts"""
    return jsonify(Config.KARNATAKA_DISTRICTS)

@app.route('/api/business-types')
def get_business_types():
    """Get all business types"""
    return jsonify(Config.BUSINESS_TYPES)

def generate_demo_data(district, business_type):
    """Generate comprehensive demo data for any category"""
    demo_businesses = []
    
    # Sample business names by category
    category_samples = {
        'Hospital & Medical': [
            'Apollo Hospital', 'Manipal Hospital', 'Fortis Hospital', 
            'Columbia Asia Hospital', 'Narayana Health', 'Sagar Hospital',
            'Mallya Hospital', 'Bowring Hospital', 'Victoria Hospital'
        ],
        'Motorcycle Showroom': [
            'Honda Motorcycles', 'Hero Showroom', 'Bajaj Auto', 
            'TVS Motors', 'Royal Enfield', 'Yamaha Motors',
            'Suzuki Motorcycles', 'KTM Showroom', 'Ducati Showroom'
        ],
        'College & School': [
            'Christ University', 'RV College of Engineering', 'St. Joseph\'s College',
            'Mallya Aditi International School', 'National Public School',
            'Indian Institute of Management', 'MS Ramaiah College',
            'KLE College', 'Jain University'
        ],
        'Retail Store': [
            'Reliance Retail', 'Spar Hypermarket', 'More Retail',
            'D-Mart', 'Star Bazaar', 'Big Bazaar',
            'Shriram Stores', 'Namdhari Fresh', 'Foodworld'
        ],
        'Corporate Agency': [
            'Infosys', 'Wipro', 'TCS',
            'Accenture', 'Capgemini', 'Deloitte',
            'PwC', 'KPMG', 'EY'
        ],
        'Real Estate & Builders': [
            'Prestige Group', 'Brigade Group', 'Sobha Developers',
            'Godrej Properties', 'Puravankara', 'Embassy Group',
            'Salarpuria Sattva', 'Mantri Developers', 'RMZ Corp'
        ],
        'Jewelry Store': [
            'Tanishq', 'Joy Alukkas', 'Malabar Gold',
            'Bhima Jewellers', 'Abaran Jewellers', 'Kirtilal',
            'PC Jewellers', 'Senco Gold', 'Joyalukkas'
        ]
    }
    
    # Get samples for the category or use default
    samples = category_samples.get(business_type, [
        f'Sample {business_type} {i+1}' for i in range(10)
    ])
    
    # Generate leads
    for i, name in enumerate(samples[:15]):
        is_premium = i % 2 == 0
        warm_score = 3 if is_premium else 1
        
        demo_businesses.append({
            'company_name': f"{name}",
            'address': f"Main Road, {district}, Karnataka",
            'contact': f"98{str(1000000000 + i)[:10]}",
            'city': district,
            'category': business_type,
            'source': 'Demo Data',
            'is_premium': is_premium,
            'is_active_advertiser': i < 3,
            'warm_reason': 'Premium Listing' if is_premium else ('Active Advertiser' if i < 3 else None),
            'decision_maker': f"Dr. {['Rajesh', 'Priya', 'Anand', 'Suresh', 'Meena'][i % 5]} Kumar",
            'email': f"{name.lower().replace(' ', '')}@company.com",
            'direct_phone': f"98{str(1000000000 + i)[:10]}",
            'title': ['Director', 'Marketing Head', 'Owner', 'CEO', 'Manager'][i % 5]
        })
    
    return demo_businesses

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)