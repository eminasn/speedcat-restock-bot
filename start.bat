@echo off
title Speedcat Restock-Bot
cd /d "%~dp0"
:loop
python speedcat_bot.py
echo Bot beendet - Neustart in 30 Sekunden (Fenster schliessen zum Beenden)...
timeout /t 30 >nul
goto loop
