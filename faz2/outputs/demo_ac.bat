@echo off
REM Adim adim canli demoyu (proje_demo.ipynb) Jupyter'de acar. Tum hucreleri calistirmak ~7-10 dk surer.
cd /d "%~dp0..\.."
call .venv\Scripts\activate.bat
cd faz2\outputs\notebooks
jupyter notebook proje_demo.ipynb
