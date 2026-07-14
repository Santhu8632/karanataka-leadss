# analyzer/warm_lead_filter.py
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class WarmLeadFilter:
    def __init__(self):
        self.warm_criteria = {
            'premium_listing': 'Business is paying for premium listing',
            'active_ads': 'Running Facebook/Instagram ads',
            'new_business': 'Recently registered business'
        }
    
    def filter_warm_leads(self, businesses):
        """
        Filter and flag warm leads
        """
        warm_leads = []
        
        for business in businesses:
            warm_score = 0
            warm_reasons = []
            
            # Check for premium/verified listing
            if business.get('is_premium', False):
                warm_score += 3
                warm_reasons.append('Premium/Verified Listing')
            
            # Check for active advertising
            if business.get('is_active_advertiser', False):
                warm_score += 5
                warm_reasons.append('Active Social Media Advertising')
            
            # Check if warm reason is already set by scrapers
            if business.get('warm_reason'):
                warm_score += 2
                if business.get('warm_reason') not in warm_reasons:
                    warm_reasons.append(business.get('warm_reason'))
            
            # Categorize the lead
            lead_status = 'Cold'
            if warm_score >= 5:
                lead_status = '🔥 High Intent'
            elif warm_score >= 3:
                lead_status = '⭐⭐ Warm'
            elif warm_score >= 1:
                lead_status = '⭐ Low Intent'
            
            # Add to business data
            business.update({
                'warm_score': warm_score,
                'warm_reasons': warm_reasons,
                'lead_status': lead_status
            })
            
            if warm_score > 0:
                warm_leads.append(business)
                
        return warm_leads
    
    def generate_lead_summary(self, all_leads):
        """
        Generate summary statistics
        """
        total = len(all_leads)
        warm_count = sum(1 for lead in all_leads if lead.get('warm_score', 0) >= 3)
        high_intent_count = sum(1 for lead in all_leads if lead.get('warm_score', 0) >= 5)
        
        return {
            'total_leads': total,
            'warm_leads': warm_count,
            'high_intent_leads': high_intent_count,
            'conversion_rate': f"{(high_intent_count/total*100 if total > 0 else 0):.1f}%"
        }