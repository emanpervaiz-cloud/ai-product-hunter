@echo off
echo 🚀 Starting AliExpress Scraper on port 8000...
start cmd /k "python aliexpress_scraper.py"
timeout /t 2
echo 🚀 Starting Alibaba Scraper on port 8001...
start cmd /k "python alibaba_scraper.py"
echo.
echo ✅ Both scrapers are running!
echo 🔗 AliExpress: http://localhost:8000
echo 🔗 Alibaba: http://localhost:8001
echo.
echo You can now go to n8n and click 'Execute Workflow'.
pause
