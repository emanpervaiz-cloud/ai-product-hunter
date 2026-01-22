import os
import json
import httpx
from typing import List, Dict, Any
from dotenv import load_dotenv

# Load environment variables (including OPENROUTER_API_KEY)
load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"


async def score_products_with_ai(products: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Call OpenRouter to score products. Falls back gracefully on error."""
    if not products:
        return products

    if not OPENROUTER_API_KEY:
        # No key configured, just return products as-is
        print("⚠️ OPENROUTER_API_KEY not set. Skipping AI scoring.")
        return products

    # Prepare a compact list for the LLM (avoid sending unnecessary fields)
    slim_products = [
        {
            "index": i,
            "name": p.get("product_name") or p.get("title") or "",
            "price": p.get("cost_price"),
            "orders": p.get("orders"),
            "seller_rating": p.get("seller_rating"),
            "category": p.get("category"),
            "shipping_time": p.get("shipping_time"),
            "platform": p.get("platform"),
        }
        for i, p in enumerate(products)
    ]

    system_prompt = (
        "You are a product research expert helping to find winning e-commerce products. "
        "Score each product from 0 to 100 based on: demand (orders), profit potential (price), "
        "seller reliability, and general trend potential. Higher is better."
    )

    user_prompt = (
        "Here is a JSON array of products. For each one, return a JSON array where each item has: "
        "'index' (same index as input), 'ai_score' (integer 0-100), and 'reason' (short text). "
        "Respond with JSON ONLY, no extra text.\n\n" + json.dumps(slim_products, ensure_ascii=False)
    )

    payload = {
        "model": "openai/gpt-4o-mini",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": 0.2,
    }

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
    }

    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            resp = await client.post(OPENROUTER_API_URL, headers=headers, json=payload)
            if resp.status_code != 200:
                print(f"⚠️ OpenRouter error {resp.status_code}: {resp.text[:200]}")
                return products

            data = resp.json()
            content = data["choices"][0]["message"]["content"]

            # Parse JSON from the model's response
            try:
                scores = json.loads(content)
            except json.JSONDecodeError:
                # Try to recover if the model wrapped JSON in backticks or text
                cleaned = content.strip().strip("` \n")
                cleaned = cleaned.replace("```json", "").replace("```", "")
                scores = json.loads(cleaned)

            # Map index -> score info
            score_map = {item.get("index"): item for item in scores if isinstance(item, dict)}

            for i, p in enumerate(products):
                info = score_map.get(i)
                if info is not None:
                    try:
                        p["ai_score"] = int(info.get("ai_score", 0))
                        p["ai_reason"] = info.get("reason", "")
                    except Exception:
                        p["ai_score"] = 0
                else:
                    p["ai_score"] = 0

            return products

    except Exception as e:
        print(f"⚠️ OpenRouter exception: {e}")
        return products
