XGBoost, tohum 0, dağıtım içi test kümesi. Her görevde modelin en emin olduğu doğru ve yanlış tahminlerden birer örnek (p = pozitif sınıf olasılığı; eşik `tune` kümesinde seçildi).

**ACSIncome** (eşik 0,39)

| Tür | Gerçek | p | AGEP | WKHP | SCHL | OCCP | COW |
|---|---|---|---|---|---|---|---|
| Doğru pozitif (en emin) | 1 | 0,992 | 57 | 50.0 | 22.0 | 300.0 | 1.0 |
| Doğru negatif (en emin) | 0 | 0,000 | 18 | 20.0 | 14.0 | 4220.0 | 1.0 |
| Yanlış pozitif (en emin) | 0 | 0,976 | 52 | 80.0 | 22.0 | 3850.0 | 5.0 |
| Yanlış negatif (en emin) | 1 | 0,001 | 18 | 32.0 | 16.0 | 4020.0 | 1.0 |

**ACSEmployment** (eşik 0,43)

| Tür | Gerçek | p | AGEP | SCHL | MAR | DIS | MIL |
|---|---|---|---|---|---|---|---|
| Doğru pozitif (en emin) | 1 | 0,977 | 40 | 23.0 | 1 | 2 | 4.0 |
| Doğru negatif (en emin) | 0 | 0,000 | 15 | 12.0 | 5 | 1 | nan |
| Yanlış pozitif (en emin) | 0 | 0,962 | 42 | 23.0 | 1 | 2 | 4.0 |
| Yanlış negatif (en emin) | 1 | 0,004 | 90 | 16.0 | 2 | 1 | 4.0 |

**UCI Readmission** (eşik 0,11)

| Tür | Gerçek | p | age | number_inpatient | number_emergency | discharge_disposition_id | num_medications |
|---|---|---|---|---|---|---|---|
| Doğru pozitif (en emin) | 1 | 0,589 | [60-70) | 4 | 0 | 1 | 11 |
| Doğru negatif (en emin) | 0 | 0,008 | [80-90) | 0 | 0 | 11 | 17 |
| Yanlış pozitif (en emin) | 0 | 0,541 | [50-60) | 1 | 0 | 2 | 12 |
| Yanlış negatif (en emin) | 1 | 0,034 | [70-80) | 0 | 0 | 1 | 14 |
