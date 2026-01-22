@echo off
echo 🚀 Launching Product Hunt Agent...
python main.py --limit 10 --webhook "https://n8n.srv826531.hstgr.cloud/webhook/dd8bf136-5a16-45b8-93f8-8b2831b1881c"
echo.
echo ✅ Scan Complete!
echo 📄 Results saved to latest_hunt.json
pause
