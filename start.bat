@echo off
echo Gyumolcsfelismero inditasa...
echo.

REM Virtualis kornyezet aktivalasa, ha letezik
if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
)

python app.py
pause
