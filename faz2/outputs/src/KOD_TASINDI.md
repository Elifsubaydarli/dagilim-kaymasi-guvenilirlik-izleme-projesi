# Kod taşındı

Faz 2 kodu artık depo kökündeki `src/` klasöründe, Faz 1 yapısına göre 5 aşamadadır:

| Aşama | Klasör | Eski dosya (burada) | Yeni dosya |
|---|---|---|---|
| Ortak ayarlar | `src/` | `config.py` | `src/config.py` (ön işleme: `src/data/preprocessing.py`) |
| 1. Veri | `src/data/` | `data_tasks.py` | `src/data/data_tasks.py` |
| 2. Modeller | `src/models/` | `models.py` | `src/models/train_models.py` |
| 3. Kaymalar | `src/shifts/` | `shifts.py` | `src/shifts/controlled_shifts.py` |
| 4. Sinyaller | `src/signals/` | `monitor.py` | `src/signals/drift_signals.py` |
| 5. Değerlendirme | `src/evaluation/` | `analysis.py`, `extra_figures.py`, `ek_ciktilar.py`, `literatur_deneyleri.py` | aynı adlarla `src/evaluation/` |

Çıktılar yine `faz2/outputs/results`, `tables` ve `figures` klasörlerine yazılır.
Komutlar için depo kökündeki `README.md` dosyasına bakın.
