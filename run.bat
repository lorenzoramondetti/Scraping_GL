@echo off
title Estrattore Scoping Review Pro
echo ==============================================================
echo        ESTRATTORE SCOPING REVIEW PRO - GUI VERSION
echo ==============================================================
echo.
echo Controllo e installo i requisiti necessari (potrebbe volerci qualche istante)...
python -m pip install -r requirements.txt

echo.
echo Avvio l'interfaccia grafica...
echo --------------------------------------------------------------
python main_gui.py
echo --------------------------------------------------------------
pause
