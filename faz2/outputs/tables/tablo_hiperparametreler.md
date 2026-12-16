| Görev | Model | Seçilen parametreler | Ayar AUC |
|---|---|---|---|
| ACSEmployment | CNN | {"lr": 0.001, "channels": 16} | 0.897 |
| ACSEmployment | LR | {"C": 10.0} | 0.868 |
| ACSEmployment | RF | {"max_depth": 24, "min_samples_leaf": 5} | 0.895 |
| ACSEmployment | XGB | {"max_depth": 4, "learning_rate": 0.1, "n_estimators": 1000} | 0.899 |
| ACSIncome | CNN | {"lr": 0.001, "channels": 16} | 0.899 |
| ACSIncome | LR | {"C": 1.0} | 0.901 |
| ACSIncome | RF | {"max_depth": 24, "min_samples_leaf": 5} | 0.892 |
| ACSIncome | XGB | {"max_depth": 6, "learning_rate": 0.1, "n_estimators": 1000} | 0.912 |
| DiabetesReadmission | CNN | {"lr": 0.001, "channels": 16} | 0.657 |
| DiabetesReadmission | LR | {"C": 0.1} | 0.683 |
| DiabetesReadmission | RF | {"max_depth": 24, "min_samples_leaf": 20} | 0.688 |
| DiabetesReadmission | XGB | {"max_depth": 6, "learning_rate": 0.05} | 0.692 |
