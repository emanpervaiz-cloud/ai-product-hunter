import asyncio
from typing import List

from fastapi import FastAPI
from pydantic import BaseModel
from scrapers.proxy_scraper import scrape_alibaba as rss_scrape_alibaba

app = FastAPI()

class ScrapeRequest(BaseModel):
    webhook_url: str = ""
    max_products: int = 20

@app.post("/scrape/alibaba")
async def scrape_alibaba_endpoint(payload: ScrapeRequest):
    print(f"n8n Request: Hunting Alibaba Trends (Max: {payload.max_products})")
    products = await rss_scrape_alibaba(payload.max_products)
    return {"products": products, "count": len(products)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
