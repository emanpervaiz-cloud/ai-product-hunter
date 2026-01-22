@echo off
echo 🛠️  n8n Workflow Manager
echo.
echo 1. Sync Workflow (Upload/Update)
echo 2. Check Execution History
echo 3. Exit
echo.
set /p choice="Enter choice (1, 2, or 3): "

if "%choice%"=="1" goto sync
if "%choice%"=="2" goto history
if "%choice%"=="3" goto end

:sync
python n8n_manager.py
pause
goto end

:history
python n8n_manager.py --history
pause
goto end

:end
exit
