@echo off
cd /d "C:\Users\User\OneDrive\Desktop\GoldPriceML\gold_price_project"
echo Starting Gold Price Update: %date% %time% > daily_update_log.txt
python manage.py simple_daily_update >> daily_update_log.txt 2>&1
echo. >> daily_update_log.txt
echo Update completed: %date% %time% >> daily_update_log.txt