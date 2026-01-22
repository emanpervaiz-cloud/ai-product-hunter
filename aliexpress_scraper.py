import asyncio
import json
from typing import List

from fastapi import FastAPI
from pydantic import BaseModel
from scrapers.proxy_scraper import scrape_aliexpress as rss_scrape_aliexpress

app = FastAPI()

class ScrapeRequest(BaseModel):
    webhook_url: str = ""
    max_products: int = 20

@app.post("/scrape/aliexpress")
async def scrape_aliexpress_endpoint(payload: ScrapeRequest):
    print(f"n8n Request: Hunting AliExpress Trends (Max: {payload.max_products})")
    products = await rss_scrape_aliexpress(payload.max_products)
    return {"products": products, "count": len(products)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
