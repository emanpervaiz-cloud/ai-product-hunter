# AI Product Hunter Agent

This project is an automated **AI Product Hunter** that discovers trending products via RSS (proxy for AliExpress/Alibaba), enriches them with AI scores, and sends them to an n8n workflow for filtering, reporting, and further automation.

---

## Features

- **Product discovery via RSS proxy** (avoids CAPTCHA on AliExpress/Alibaba).
- **Multi-platform abstraction**: treats Alibaba / AliExpress as trend sources.
- **AI scoring with OpenRouter** (GPT-based scoring of product potential).
- **n8n integration via webhook** for downstream workflows and reporting.
- **Automatic fallback** from production webhook to test webhook if production is inactive.

---

## Project Structure

- `main.py` – Entry point to run the Product Hunter locally and send results to n8n.
- `ai_scorer.py` – Uses OpenRouter API to assign AI scores and reasons to each product.
- `scrapers/`
  - `proxy_scraper.py` – Fetches trending topics from Google News RSS and converts them into product-like entries.
  - `utils.py` – Webhook sender and (optional) image downloader utilities.
- `n8n_manager.py` – Syncs the workflow JSON into your cloud n8n instance via its public API.
- `product-hunter-workflow.json` – n8n workflow definition (`AI Product Hunter Agent v2`).

> **Note:** Secrets (API keys, webhook URLs) are read from a local `.env` file and are _not_ committed.

---

## Prerequisites

- Python 3.10+ installed and available on PATH.
- `pip` available to install dependencies.
- A running **n8n** instance (cloud in your case).
- An **OpenRouter** account and API key (for AI scoring).

---

## Installation

From the project folder:

```bash
pip install -r requirements.txt
```

If you do not have a `requirements.txt`, minimally install:

```bash
pip install httpx python-dotenv aiofiles
```

---

## Environment Variables (.env)

Create a file named `.env` in the project root with:

```env
# n8n API
N8N_API_KEY=your-n8n-api-key
N8N_BASE_URL=https://your-n8n-domain.com/api/v1

# OpenRouter for AI scoring
OPENROUTER_API_KEY=your-openrouter-api-key
```

> **Do not commit `.env` to GitHub.** It should remain local and private.

---

## Syncing the n8n Workflow

The workflow file `product-hunter-workflow.json` contains the `AI Product Hunter Agent v2` definition.

To sync it to your n8n instance and activate it:

```bash
python n8n_manager.py --sync
```

This will:

1. Upload or update the workflow in n8n.
2. Activate it (so the production webhook URL works).

---

## Running the Product Hunter

From the project root, run:

```bash
python main.py --limit 5
```

This will:

1. Fetch trending topics from RSS and build a product list.
2. Call OpenRouter to score each product (`ai_score`, `ai_reason`).
3. Send all products to the n8n webhook (`AI Product Hunter Agent v2`).
4. n8n will run the `Webhook → Evaluator → SetData → Report` chain and generate a daily summary.

You can change `--limit` to control how many products per platform are evaluated.

---

## Sending This Project to GitHub

Below is a simple flow to push this folder to a new GitHub repository.

1. **Create a new empty repo on GitHub** (no README, no .gitignore) – copy its HTTPS URL (e.g. `https://github.com/yourname/ai-product-hunter.git`).
2. **In PowerShell, inside the project folder**:

```powershell
cd "c:\Users\HP\my qoder"

# Initialize git (if not already)
git init

# Make sure .env is ignored (if you create .gitignore manually)
# echo .env >> .gitignore

# Stage files
git add .

# First commit
git commit -m "Initial AI Product Hunter Agent setup"

# Add the remote (replace URL with your repo URL)
git remote add origin https://github.com/yourname/ai-product-hunter.git

# Push to GitHub (main branch)
git branch -M main
git push -u origin main
```

> If `git` asks for your username/password or token, use your GitHub credentials or a personal access token.

Once this is done, your entire project (without secrets) will be available on GitHub.

---

## Next Ideas

- Add more detailed scoring dimensions (Facebook Ads angle, creative hooks, problem–solution fit).
- Extend the workflow in n8n to write results to Google Sheets, Airtable, or send them to Telegram/Discord.
- Add a scheduler (cron) in n8n so the hunt runs automatically every day.
