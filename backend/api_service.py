from urllib.parse import urlparse, parse_qs
from serpapi import GoogleSearch
from backend.config import SERPAPI_KEY

def extract_product_name_from_url(url):
    """Extract product name from various e-commerce URLs"""
    if not url or not url.startswith('http'):
        return None
    
    try:
        # For Amazon URLs
        if 'amazon' in url.lower():
            # Try to extract from URL path
            parsed = urlparse(url)
            path_parts = [p for p in parsed.path.split('/') if p]
            if path_parts:
                # Usually product name is in the path
                product_name = path_parts[-1].replace('-', ' ').title()
                return product_name
        
        # For Flipkart URLs
        if 'flipkart' in url.lower():
            parsed = urlparse(url)
            path_parts = [p for p in parsed.path.split('/') if p]
            if len(path_parts) >= 2:
                product_name = path_parts[-1].replace('-', ' ').title()
                return product_name
        
        # For Meesho URLs
        if 'meesho' in url.lower():
            parsed = urlparse(url)
            path_parts = [p for p in parsed.path.split('/') if p]
            if path_parts:
                product_name = path_parts[-1].replace('-', ' ').title()
                return product_name
        
        # Generic extraction
        parsed = urlparse(url)
        query_params = parse_qs(parsed.query)
        if 'q' in query_params:
            return query_params['q'][0]
        
        # Fallback to last path segment
        path_parts = [p for p in parsed.path.split('/') if p]
        if path_parts:
            return path_parts[-1].replace('-', ' ').title()
        
        return None
    except Exception:
        return None

def normalize_source_name(source):
    """Normalize source name - clean up common variations"""
    if not source:
        return None
    
    source_lower = source.lower()
    
    # Normalize common platform names
    if 'meesho' in source_lower:
        return 'Meesho'
    elif 'flipkart' in source_lower:
        return 'Flipkart'
    elif 'amazon' in source_lower:
        return 'Amazon'
    elif 'walmart' in source_lower:
        return 'Walmart'
    elif 'target' in source_lower:
        return 'Target'
    elif 'ebay' in source_lower:
        return 'eBay'
    elif 'etsy' in source_lower:
        return 'Etsy'
    else:
        # Return the source as-is, but capitalize properly
        return source.strip()

def search_products(query, location="India", gl="in", hl="en"):
    """
    Search for products using SerpAPI Google Shopping API
    
    Args:
        query: Product name or search query
        location: Location for search (default: India)
        gl: Country code (default: in for India)
        hl: Language code (default: en for English)
    
    Returns:
        dict with 'success', 'data', and 'error' keys
    """
    if not SERPAPI_KEY:
        return {
            'success': False,
            'error': 'SERPAPI_KEY not configured'
        }
    
    # If query looks like a URL, extract product name
    if query.startswith('http'):
        extracted_name = extract_product_name_from_url(query)
        if extracted_name:
            query = extracted_name
    
    params = {
        'engine': 'google_shopping',
        'q': query,
        'api_key': SERPAPI_KEY,
        'google_domain': 'google.com',
        'gl': gl,
        'hl': hl,
        'num': 100  # Get more results to filter
    }
    
    try:
        search = GoogleSearch(params)
        data = search.get_dict()
        
        if 'error' in data:
            return {
                'success': False,
                'error': data.get('error', 'API error occurred')
            }
        
        # Extract shopping results
        shopping_results = data.get('shopping_results', [])
        
        # Process all results from all platforms (dynamic)
        processed_results = []
        for result in shopping_results:
            source = result.get('source', '')
            if not source:
                continue  # Skip results without a source
            
            normalized_source = normalize_source_name(source)
            
            # Extract price - prefer extracted_price (float) over price (string)
            price = result.get('extracted_price')
            if price is None:
                # Try to extract from price string if available
                price_str = result.get('price', '')
                if price_str:
                    try:
                        # Remove currency symbols and extract number
                        # Handle formats like "$6.97", "$1,234.56", etc.
                        cleaned = price_str.replace('$', '').replace(',', '').strip()
                        price = float(cleaned)
                    except (ValueError, AttributeError):
                        price = None
            
            product_data = {
                'title': result.get('title', ''),
                'price': price,
                'source': normalized_source,
                'rating': result.get('rating'),  # Can be None
                'reviews': result.get('reviews') or 0,  # Convert None to 0
                'availability': result.get('delivery', 'Not specified'),
                'product_link': result.get('product_link', ''),
                'thumbnail': result.get('thumbnail') or result.get('serpapi_thumbnail', ''),
                'original_source': source
            }
            processed_results.append(product_data)
        
        # Group by platform and get best match from each platform
        # This ensures we show one product per platform (the best one)
        platform_products = {}
        for product in processed_results:
            platform = product['source']
            if platform not in platform_products:
                platform_products[platform] = product
            else:
                # Keep the one with better rating or more reviews
                # Handle None values by converting to 0
                current = platform_products[platform]
                product_rating = product.get('rating') or 0
                product_reviews = product.get('reviews') or 0
                current_rating = current.get('rating') or 0
                current_reviews = current.get('reviews') or 0
                
                # Prefer products with better ratings, or more reviews if ratings are equal
                if (product_rating > current_rating or
                    (product_rating == current_rating and product_reviews > current_reviews)):
                    platform_products[platform] = product
        
        # Convert to list and sort by price (lowest first) for better comparison
        final_results = list(platform_products.values())
        final_results.sort(key=lambda x: x.get('price') or float('inf'))
        
        return {
            'success': True,
            'data': final_results,
            'total_results': len(final_results),
            'query': query
        }
    
    except Exception as e:
        return {
            'success': False,
            'error': f'Error processing results: {str(e)}'
        }

def get_product_comparison(query, location="India", gl="in", hl="en"):
    """
    Get product comparison data for a query
    
    Returns products from all available platforms dynamically
    """
    result = search_products(query, location, gl, hl)
    
    if not result['success']:
        return result
    
    # Get all platforms found in the results
    platforms_found = {p['source'] for p in result['data']}
    
    return {
        'success': True,
        'query': query,
        'products': result['data'],
        'platforms_found': sorted(list(platforms_found)),  # Sorted for consistency
        'total_platforms': len(platforms_found)
    }

