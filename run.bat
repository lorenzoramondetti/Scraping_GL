@echo off
title Guideline Extractor
echo ==============================================================
echo        GUIDELINE EXTRACTOR - GUI VERSION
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
