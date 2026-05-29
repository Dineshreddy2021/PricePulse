"""
AI Service for generating product insights using Google Gemini API
"""
import google.genai as genai
from backend.config import GEMINI_API_KEY
from typing import List, Dict, Optional
import logging

logger = logging.getLogger(__name__)

def get_ai_insights(query: str, products: List[Dict]) -> Dict:
    """
    Generate AI insights about products using Gemini API
    
    Args:
        query: Product search query
        products: List of product dictionaries with price, source, rating, etc.
    
    Returns:
        dict with 'success', 'insight', and 'error' keys
    """
    logger.debug(f"get_ai_insights called with query: '{query}', products count: {len(products)}")
    
    if not GEMINI_API_KEY:
        logger.warning("GEMINI_API_KEY not configured")
        return {
            'success': False,
            'error': 'GEMINI_API_KEY not configured'
        }
    
    try:
        # Configure Gemini
        logger.debug("Configuring Gemini API...")
        client = genai.Client(api_key=GEMINI_API_KEY)
        logger.debug("Gemini client initialized")
        
        # Build prompt for Gemini - Focus on general insights, not specific product analysis
        # We don't need to analyze the products, just provide general shopping advice
        prompt = f"""You are a smart shopping assistant. Provide general shopping insights and tips for this type of product.

Product/Category: {query}

Provide a brief, general insight (2-3 sentences) about:
1. Best time to buy this type of product (when prices are typically lowest - consider seasonal trends, sales events, product cycles, new model releases)
2. General price patterns and when to expect discounts (holiday sales, end-of-season, clearance periods)
3. Shopping tips specific to this product category

Focus on GENERAL advice and timing, not specific current prices or platforms. Give actionable tips that help users know WHEN to buy, not WHAT to buy right now.

Keep it friendly, concise, and actionable. Don't mention specific platforms, current prices, or analyze specific product listings."""

        # Generate response
        logger.debug("Sending prompt to Gemini API...")
        logger.debug(f"Prompt length: {len(prompt)} characters")
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt
        )
        # Extract text from response (new API may return different structure)
        if hasattr(response, 'text'):
            insight_text = response.text.strip()
        elif hasattr(response, 'candidates') and response.candidates:
            insight_text = response.candidates[0].content.parts[0].text.strip()
        else:
            insight_text = str(response).strip()
        logger.debug(f"Received response from Gemini (length: {len(insight_text)} chars)")
        logger.debug(f"Insight preview: {insight_text[:100]}...")
        
        return {
            'success': True,
            'insight': insight_text
        }
    
    except Exception as e:
        logger.error(f"Error generating AI insights: {str(e)}", exc_info=True)
        return {
            'success': False,
            'error': f'Error generating AI insights: {str(e)}'
        }

