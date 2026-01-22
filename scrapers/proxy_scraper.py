import httpx
import re
import asyncio
import xml.etree.ElementTree as ET

async def scrape_rss_trends(query: str, max_products: int):
    products = []
    print(f"Hunting for Latest Trends via RSS...")
    
    try:
        # Google News RSS is a goldmine for trending products
        url = f"https://news.google.com/rss/search?q={query.replace(' ', '+')}+product+launch+2025&hl=en-US&gl=US&ceid=US:en"
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(url)
            root = ET.fromstring(response.text)
            
            items = root.findall(".//item")
            print(f"RSS: Found {len(items)} trending topics.")
            
            for item in items[:max_products]:
                title = item.find("title").text
                link = item.find("link").text
                
                # Extract clean product name (remove source)
                clean_name = title.split(' - ')[0]
                
                if len(clean_name) > 10:
                    # Generate Sourcing Links
                    query_str = clean_name.replace(" ", "+")
                    
                    products.append({
                        "product_name": clean_name,
                        "images": [],
                        "original_image_url": "",
                        "cost_price": "19.99", # Default for new trends
                        "orders": 500, # Estimated viral potential
                        "seller_rating": 4.5,
                        "category": "Trending",
                        "shipping_time": "14", # Estimated days
                        "product_url": link,
                        "alibaba_source": f"https://www.alibaba.com/trade/search?SearchText={query_str}",
                        "aliexpress_source": f"https://www.aliexpress.com/wholesale?SearchText={query_str}",
                        "platform": "Google Trends (RSS)"
                    })
                    print(f"Found Trend: {clean_name[:30]}...")
                    if len(products) >= max_products: break
                    
    except Exception as e:
        print(f"RSS Hunter Error: {e}")
        
    return products

async def scrape_alibaba(max_products: int = 20):
    return await scrape_rss_trends("gadgets", max_products)

async def scrape_aliexpress(max_products: int = 20):
    return await scrape_rss_trends("tech", max_products)
