@echo off
REM Faz 2 ortamını kurar: depo kökünde .venv oluşturur ve paketleri yükler.
cd /d "%~dp0..\.."
if not exist .venv (
    py -3.12 -m venv .venv || python -m venv .venv
)
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
python -m pip install -r faz2\outputs\requirements.txt
echo.
echo Kurulum tamamlandi. Demo icin: faz2\outputs\demo_ac.bat
pause
