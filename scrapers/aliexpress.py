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
    """)

async def scrape_aliexpress(max_products: int = 20):
    products = []
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
            viewport={'width': 1920, 'height': 1080}
        )
        page = await context.new_page()
        await apply_stealth(page)

        print(f"Searching AliExpress (Resident Stealth)...")
        try:
            # Go to Google first
            await page.goto("https://www.google.com/search?q=aliexpress+hot+selling+2025", wait_until="load")
            await page.wait_for_timeout(3000)
            
            # Now go to AliExpress
            await page.goto("https://www.aliexpress.com/wholesale?SearchText=phone", wait_until="load", timeout=90000)
            await page.wait_for_timeout(10000)
            
            if "Captcha" in await page.title():
                print("AliExpress: Still blocked. Trying mobile site...")
                await page.goto("https://m.aliexpress.com/wholesale?SearchText=phone", wait_until="load")
                await page.wait_for_timeout(5000)

            items_data = await page.evaluate("""() => {
                const results = [];
                const cards = document.querySelectorAll('div[class*="item--container"], div[class*="search-card"], .list-item, div[class*="product-container"], [data-product-id]');
                cards.forEach(card => {
                    const titleEl = card.querySelector('h1, h2, h3, [class*="title"], [class*="name"]');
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
                print(f"AliExpress: Found {len(items_data)} products.")
                for i, item in enumerate(items_data[:max_products]):
                    try:
                        url = item['url']
                        if not url.startswith('http'): url = "https:" + url
                        img_url = item['img']
                        if img_url and not img_url.startswith('http'): img_url = "https:" + img_url
                        product_id = f"aliexpress_{i}"
                        local_img_path = await download_image(img_url, product_id, 0)
                        products.append({
                            "product_name": item['name'],
                            "images": [local_img_path],
                            "original_image_url": img_url,
                            "cost_price": item['price'],
                            "orders": 500,
                            "seller_rating": 4.8,
                            "category": "General",
                            "shipping_time": "10-15 days",
                            "product_url": url,
                            "platform": "AliExpress"
                        })
                        print(f"Scraped: {item['name'][:30]}...")
                    except Exception: continue
            else:
                print("AliExpress: No products found after stealth navigation.")
        except Exception as e:
            print(f"AliExpress Search Warning: {e}")
        await browser.close()
    return products
