import os
import httpx
import aiofiles
from typing import List

async def download_image(url: str, product_id: str, index: int) -> str:
    """Downloads an image and returns the local path."""
    if not url or not url.startswith('http'):
        return url
        
    try:
        os.makedirs("downloads", exist_ok=True)
        file_ext = url.split('.')[-1].split('?')[0] or 'jpg'
        file_name = f"{product_id}_{index}.{file_ext}"
        file_path = os.path.join("downloads", file_name)
        
        async with httpx.AsyncClient() as client:
            response = await client.get(url, timeout=10.0)
            if response.status_code == 200:
                async with aiofiles.open(file_path, mode='wb') as f:
                    await f.write(response.content)
                return os.path.abspath(file_path)
    except Exception as e:
        print(f"Error downloading image {url}: {e}")
    return url

async def send_to_webhook(webhook_url: str, data: dict):
    """Sends scraped data to n8n webhook."""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(webhook_url, json=data, timeout=30.0)
            print(f"Webhook Status: {response.status_code}")
            return response.status_code
    except Exception as e:
        print(f"Error sending to webhook: {e}")
        return 500
