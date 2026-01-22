import asyncio
import argparse
import json
from scrapers.proxy_scraper import scrape_aliexpress, scrape_alibaba
from scrapers.utils import send_to_webhook
from ai_scorer import score_products_with_ai

async def run_hunt(webhook_url: str, max_per_platform: int):
    # Default Production Webhook
    prod_webhook = "https://n8n.srv826531.hstgr.cloud/webhook/ai-product-hunter-v2"
    # Default Test Webhook (for when you click Execute in n8n)
    test_webhook = "https://n8n.srv826531.hstgr.cloud/webhook-test/ai-product-hunter-v2"
    
    if not webhook_url:
        webhook_url = prod_webhook
    
    print(f"🚀 Starting Product Hunt Agent (RSS Proxy Mode)...")
    print(f"📡 Webhook: {webhook_url}")
    
    all_products = []
    
    try:
        print("🔍 Scanning Alibaba...")
        alibaba_products = await scrape_alibaba(max_per_platform)
        all_products.extend(alibaba_products)
        
        await asyncio.sleep(2)
        
        print("🔍 Scanning AliExpress...")
        aliexpress_products = await scrape_aliexpress(max_per_platform)
        all_products.extend(aliexpress_products)
        
    except Exception as e:
        print(f"❌ Error during hunt: {e}")
    
    print(f"✅ Scraped {len(all_products)} total products.")

    # AI scoring via OpenRouter (optional, if key is set)
    all_products = await score_products_with_ai(all_products)
    print("🤖 AI scoring complete.")
    
    if webhook_url:
        print(f"📤 Sending to n8n...")
        status = await send_to_webhook(webhook_url, {"products": all_products})
        
        # If Production fails with 404, try Test Webhook automatically
        if status == 404 and webhook_url == prod_webhook:
            print("⚠️ Production Webhook is OFF. Trying Test Webhook...")
            await send_to_webhook(test_webhook, {"products": all_products})
    elif all_products:
        print("✅ Results found!")
        # Save to file for easy viewing
        with open("latest_hunt.json", "w") as f:
            json.dump(all_products, f, indent=2)
        print("Detailed results saved to latest_hunt.json")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="AI Product Hunter Agent")
    parser.add_argument("--webhook", type=str, default="https://n8n.srv826531.hstgr.cloud/webhook/ai-product-hunter-v2", help="n8n Webhook URL")
    parser.add_argument("--limit", type=int, default=20, help="Max products per platform")
    
    args = parser.parse_args()
    
    asyncio.run(run_hunt(args.webhook, args.limit))
