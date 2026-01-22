import asyncio
from playwright.async_api import async_playwright
from scrapers.utils import download_image

async def apply_stealth(page):
    await page.add_init_script("""
        Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
        window.chrome = { runtime: {} };
        Object.defineProperty(navigator, 'languages', {get: () => ['en-US', 'en']});
        Object.defineProperty(navigator, 'plugins', {get: () => [
            { description: "Portable Document Format", filename: "internal-pdf-viewer", name: "Chrome PDF Plugin" },
            { description: "", filename: "mhjfbmdgcfjbbpaeojofohoefgiehjai", name: "Chrome PDF Viewer" },
            { description: "", filename: "internal-nacl-plugin", name: "Native Client" }
        ]});
        Object.defineProperty(navigator, 'deviceMemory', {get: () => 8});
        Object.defineProperty(navigator, 'hardwareConcurrency', {get: () => 8});
    """)

async def scrape_alibaba(max_products: int = 20):
    products = []
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            viewport={'width': 1920, 'height': 1080},
            ignore_https_errors=True
        )
        page = await context.new_page()
        await apply_stealth(page)
        
        print(f"Searching Alibaba (Resident Stealth)...")
        try:
            # Go to Google first to get a referrer
            await page.goto("https://www.google.com/search?q=alibaba+trending+products+2025", wait_until="load")
            await page.wait_for_timeout(3000)
            
            # Now go to Alibaba search
            search_url = "https://www.alibaba.com/trade/search?SearchText=phone&indexArea=product_en"
            await page.goto(search_url, wait_until="load", timeout=90000)
            await page.wait_for_timeout(10000)
            
            if "Captcha" in await page.title():
                print("Alibaba: Still blocked by Captcha. Trying direct mobile URL...")
                await page.goto("https://m.alibaba.com/products/phone.html", wait_until="load")
                await page.wait_for_timeout(5000)

            items_data = await page.evaluate("""() => {
                const results = [];
                const cards = document.querySelectorAll('.search-card-item, .card-container, [data-content="productItem"], .app-search-card, .J-offer-wrapper, div[class*="offer-item"]');
                cards.forEach(card => {
                    const titleEl = card.querySelector('h1, h2, h3, .title, .name');
                    const priceEl = card.querySelector('[class*="price"]');
                    const linkEl = card.querySelector('a');
                    const imgEl = card.querySelector('img');
                    if (titleEl && priceEl && linkEl) {
                        results.push({
                            name: titleEl.innerText.trim(),
                            price: priceEl.innerText.trim(),
                            url: linkEl.href,
                            img: imgEl ? imgEl.src : ''
                        });
                    }
                });
                return results;
            }""")
            
            if items_data:
                print(f"Alibaba: Found {len(items_data)} products.")
                for i, item in enumerate(items_data[:max_products]):
                    try:
                        url = item['url']
                        if not url.startswith('http'): url = "https:" + url if url.startswith('//') else "https://www.alibaba.com" + url
                        img_url = item['img']
                        if img_url and not img_url.startswith('http'): img_url = "https:" + img_url
                        product_id = f"alibaba_{i}"
                        local_img_path = await download_image(img_url, product_id, 0)
                        products.append({
                            "product_name": item['name'],
                            "images": [local_img_path],
                            "original_image_url": img_url,
                            "cost_price": item['price'],
                            "orders": 100,
                            "seller_rating": 4.5,
                            "category": "Wholesale",
                            "shipping_time": "15-30 days",
                            "product_url": url,
                            "platform": "Alibaba"
                        })
                        print(f"Scraped: {item['name'][:30]}...")
                    except Exception: continue
            else:
                print("Alibaba: No products found after stealth navigation.")
        except Exception as e:
            print(f"Alibaba Search Warning: {e}")
        await browser.close()
    return products
