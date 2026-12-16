@echo off
REM Faz 2 deneylerinin tamamini 5 asamada sirayla calistirir (4 cekirdekli CPU'da ~3-4 saat).
REM Kod depo kokundeki src\ klasorundedir. Ham veriler depo kokundeki data\ klasorunde olmalidir:
REM   data\folktables\2014\1-Year\ss14pca.csv, ss14pmi.csv
REM   data\folktables\2018\1-Year\psam_p06.csv, psam_p26.csv
REM   data\tableshift_diabetes\diabetic_data.csv
setlocal
cd /d "%~dp0..\.."
call .venv\Scripts\activate.bat
REM 1) Veri: bolmeler -> cache\*.parquet
python src\data\data_tasks.py || goto :hata
REM 2) Modeller: LR, RF, XGB, CNN x 3 tohum (+ kisayol senaryosu modelleri)
python src\models\train_models.py || goto :hata
python src\models\train_models.py --shortcut --models LR RF XGB || goto :hata
REM 3-4) Kaymalar + sinyaller: izleme pencereleri -> cache\runs\*.parquet
for %%t in (DiabetesReadmission ACSIncome ACSEmployment) do (
    python src\signals\drift_signals.py --tasks %%t --out izleme_%%t.parquet || goto :hata
)
python src\signals\drift_signals.py --shortcut --out izleme_shortcut.parquet || goto :hata
REM 5) Degerlendirme: analiz, testler, sekil/tablolar, literatur deneyleri
python src\evaluation\analysis.py || goto :hata
python src\evaluation\literatur_deneyleri.py || goto :hata
python src\evaluation\ek_dogrulama.py --cv --olum || goto :hata
echo Tum deneyler tamamlandi. Sonuclar: faz2\outputs\results, tables, figures
pause
exit /b 0
:hata
echo HATA: bir adim basarisiz oldu.
pause
exit /b 1
