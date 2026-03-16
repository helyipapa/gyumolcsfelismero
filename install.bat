@echo off
echo ============================================
echo   Gyumolcsfelismero - Telepito
echo ============================================
echo.

REM Python keresese
where python >nul 2>&1
if %ERRORLEVEL% == 0 (
    set PYTHON=python
    goto found
)
where py >nul 2>&1
if %ERRORLEVEL% == 0 (
    set PYTHON=py
    goto found
)
echo HIBA: Python nem talalhato!
echo Telepitsd a Pythont: https://www.python.org/downloads/
pause
exit /b 1

:found
echo Python megtalaltva: %PYTHON%
%PYTHON% --version
echo.

echo Virtualis kornyezet letrehozasa...
%PYTHON% -m venv venv
if %ERRORLEVEL% NEQ 0 (
    echo Hiba a venv letrehozasanal, pip kozvetlen telepites...
    goto direct_install
)

echo Virtualis kornyezet aktivalasa...
call venv\Scripts\activate.bat

:direct_install
echo Fuggsegek telepitese...
pip install Flask torch torchvision Pillow numpy Werkzeug --index-url https://download.pytorch.org/whl/cpu -f https://download.pytorch.org/whl/torch_stable.html
if %ERRORLEVEL% NEQ 0 (
    echo Alternativ telepites...
    pip install Flask Pillow numpy Werkzeug
    pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
)

echo.
echo ============================================
echo   Telepites kesz! Az alkalmazas inditasahoz:
echo   python app.py
echo   Majd nyisd meg: http://localhost:5000
echo ============================================
pause
