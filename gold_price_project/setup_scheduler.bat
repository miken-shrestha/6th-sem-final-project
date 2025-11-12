@echo off
echo ========================================
echo    GOLD PRICE UPDATE SCHEDULER SETUP
echo ========================================
echo.

:: Check if running as admin
net session >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Please run this as Administrator!
    echo Right-click -> "Run as administrator"
    pause
    exit /b
)

echo 🔧 Creating scheduled task...
echo.

schtasks /create /tn "Daily Gold Price Update" ^
 /tr "C:\Users\User\OneDrive\Desktop\GoldPriceML\gold_price_project\daily_gold_update.bat" ^
 /sc daily /st 09:00 /ru SYSTEM /rl HIGHEST ^
 /f

if %errorlevel% equ 0 (
    echo ✅ Scheduled task created successfully!
    echo.
    echo 📋 Task Details:
    schtasks /query /tn "Daily Gold Price Update" /fo list
    echo.
    echo 🎯 The task will run daily at 9:00 AM
    echo 📍 Location: C:\Users\User\OneDrive\Desktop\GoldPriceML\gold_price_project\daily_gold_update.bat
) else (
    echo ❌ Failed to create scheduled task!
    echo Please check the path and try again.
)

echo.
echo 🧪 You can test the task by running:
echo    daily_gold_update.bat
echo.
pause