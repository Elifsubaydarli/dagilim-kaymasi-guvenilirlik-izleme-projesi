"""proje_demo.ipynb not defterini üretir (hücreleri burada düzenleyin, sonra çalıştırın):

    python olustur_demo.py
    jupyter nbconvert --to notebook --execute --inplace proje_demo.ipynb
"""
import nbformat as nbf

nb = nbf.v4.new_notebook()
C = []


def md(s):
    C.append(nbf.v4.new_markdown_cell(s.strip()))


def code(s):
    C.append(nbf.v4.new_code_cell(s.strip()))


md("""
# Dağılım Kaymasına Duyarlı Güvenilirlik İzleme: Adım Adım Canlı Demo

**Elif Su Baydarlı (241230017) · Zehra Akgül (241230036)**
Uygulamalı Yapay Zeka · Konya Teknik Üniversitesi · Ders sorumlusu: Dr. Öğr. Üyesi Hayri İncekara

Bu not defteri projenin tüm hattını **küçültülmüş ölçekte ve birkaç dakikada** baştan çalıştırır:

1. Veri yükleme ve keşif (UCI Diabetes 130-US Hospitals)
2. Ön işleme ve hasta bazlı bölme (veri sızıntısı yok)
3. Dört modelin eğitimi: Lojistik Regresyon, Random Forest, XGBoost ve uygun olmayan mimari olarak 1B CNN
4. Performans metrikleri (Accuracy, F1, ROC-AUC, PR-AUC, Brier, ECE) ve görselleştirme
5. Kontrollü dağılım kaymaları (kovaryat, eksik veri, gürültü, doğal alan kayması, kavram)
6. Etiketsiz izleme sinyalleri, %5 yanlış alarm eşiği ve trafik ışığı (yeşil/sarı/kırmızı) çıktısı
7. Tam deneyin (3 görev, 16.200 pencere) sonuçlarının özeti

Tam deney `run_all.bat` (Windows) veya `run_all.sh` ile yeniden üretilir; burada aynı kod modülleri kullanılır (depo kökündeki `src/`: data → models → shifts → signals → evaluation).
""")

code("""
import sys, time, warnings
from pathlib import Path
warnings.filterwarnings("ignore")
SRC = Path.cwd().parents[2] / "src"   # depo kökündeki src/ (5 aşama)
sys.path.insert(0, str(SRC))

import numpy as np, pandas as pd, matplotlib.pyplot as plt
from scipy import sparse
from sklearn.metrics import roc_curve
import config as C, models as M
from data import data_tasks as D
from shifts import controlled_shifts as S
from signals import drift_signals as MON

pd.set_option("display.precision", 3)
plt.rcParams.update({"figure.dpi": 110, "axes.grid": True, "grid.alpha": .3})
print("Veri klasörü:", C.DATA_DIR)
""")

md("""
## 1. Veri yükleme ve keşif

UCI Diabetes 130-US Hospitals (1999–2008): 130 ABD hastanesinde diyabetik hasta yatışları.
**Hedef:** hastanın 30 gün içinde yeniden yatırılması (`readmitted == "<30"`).
**Doğal kayma:** TableShift'teki alan tanımına göre acil servisten gelen yatışlar (`admission_source_id == 7`) alan dışı (OOD) bağlamdır.
""")

code("""
ham = pd.read_csv(C.DATA_DIR / "tableshift_diabetes" / "diabetic_data.csv", na_values=["?"], low_memory=False)
print("Satır x sütun:", ham.shape, "| benzersiz hasta:", ham.patient_nbr.nunique())
print("\\nreadmitted dağılımı:"); print(ham.readmitted.value_counts())
eksik = ham.isna().mean().sort_values(ascending=False).head(8)
fig, ax = plt.subplots(1, 2, figsize=(11, 3.4))
eksik.plot.barh(ax=ax[0], color="#4C72B0"); ax[0].set_title("En yüksek eksik değer oranları"); ax[0].invert_yaxis()
ham.readmitted.eq("<30").map({True: "<30 gün (pozitif)", False: "Diğer"}).value_counts().plot.bar(ax=ax[1], color=["#999", "#C44E52"], rot=0)
ax[1].set_title("Sınıf dağılımı (dengesiz)"); plt.tight_layout(); plt.show()
""")

md("""
## 2. Ön işleme ve hasta bazlı bölme

* `race` eksik satırlar çıkarılır; aynı hastanın kayıtları farklı bölmelere düşmez (`patient_nbr`).
* Faz 1 ile aynı bölme: kaynak hastalar %80 eğitim / %20 iç doğrulama; iç doğrulama hastaları üçe ayrılır (`tune` / `calib` / `test`); acil servis yatışları ayrı OOD bağlam.
* Sayısal: medyan doldurma + standartlaştırma · Kategorik: "Eksik" kategorisi + one-hot. **Tüm dönüşümler yalnızca eğitimde öğrenilir.**
""")

code("""
bolme = D.prepare_diabetes()
pd.DataFrame({k: {"satır": len(v), "pozitif oranı": v.target.mean()} for k, v in bolme.items()}).T
""")

code("""
task = "DiabetesReadmission"
train, tune, calib, test, ood = (bolme[k].reset_index(drop=True) for k in ["train", "tune", "calib", "test", "ood_domain"])
feats = C.features(task)
pre = C.build_preprocessor(task).fit(train[feats])
Z, y = sparse.csr_matrix(pre.transform(train[feats])), train.target.to_numpy()
Zv, yv = sparse.csr_matrix(pre.transform(tune[feats])), tune.target.to_numpy()
print("Ham özellik:", len(feats), "→ one-hot sonrası:", Z.shape[1], "sütun | eğitim satırı:", Z.shape[0])
""")

md("""
## 3. Dört modelin eğitimi

| Model | Kayıp fonksiyonu | Seçilen parametreler (ızgara aramasıyla, `tune` ROC-AUC) |
|---|---|---|
| Lojistik Regresyon | L2 cezalı log-loss | C = 0,1 |
| Random Forest | Gini safsızlığı | 200 ağaç, derinlik 24, yaprak ≥ 20 |
| XGBoost | `binary:logistic` log-loss, erken durdurma | derinlik 6, öğrenme oranı 0,05 |
| 1B CNN (uygun olmayan kontrol) | BCEWithLogits, Adam | lr = 10⁻³, 16 kanal |

1B CNN, tablosal girdiyi bir diziymiş gibi işler; sütun sırasının anlamı olmadığı için bu veri tipine **uygun olmayan** mimari olarak bilerek seçilmiştir.
""")

code("""
PARAMS = {"LR": {"C": 0.1}, "RF": {"max_depth": 24, "min_samples_leaf": 20},
          "XGB": {"max_depth": 6, "learning_rate": 0.05}, "CNN": {"lr": 1e-3, "channels": 16}}
modeller, satirlar = {}, []
for ad, prm in PARAMS.items():
    t0 = time.time()
    est = M.fit_estimator(ad, prm, 0, Z, y, Zv, yv)
    thr = M.best_f1_threshold(yv, est.predict_proba(Zv)[:, 1])
    fm = M.FittedModel(task, ad, pre, est, threshold=thr, params=prm)
    modeller[ad] = fm
    for bag, df in [("Dağıtım içi test", test), ("Doğal kayma (acil servis)", ood)]:
        r = M.evaluate(df.target.to_numpy(), fm.predict_proba(df), thr)
        satirlar.append({"Model": ad, "Bağlam": bag, **{k: r[k] for k in ["accuracy", "f1", "roc_auc", "pr_auc", "brier", "ece"]}})
    print(f"{ad}: {time.time()-t0:.0f} sn")
perf = pd.DataFrame(satirlar)
perf.pivot(index="Model", columns="Bağlam", values="roc_auc").round(3)
""")

code("""
perf.set_index(["Model", "Bağlam"]).round(3)
""")

code("""
fig, ax = plt.subplots(1, 3, figsize=(14, 3.8))
for ad, fm in modeller.items():
    fpr, tpr, _ = roc_curve(test.target, fm.predict_proba(test))
    ax[0].plot(fpr, tpr, label=ad)
ax[0].plot([0, 1], [0, 1], "k--", lw=.8); ax[0].set(title="ROC eğrileri (dağıtım içi test)", xlabel="FPR", ylabel="TPR"); ax[0].legend()
p = perf.pivot(index="Model", columns="Bağlam", values="roc_auc").loc[list(PARAMS)]
p.plot.bar(ax=ax[1], rot=0, ylim=(.5, .8)); ax[1].set_title("ROC-AUC: ID vs doğal kayma"); ax[1].legend(fontsize=8)
h = pd.DataFrame(modeller["CNN"].est.history)
ax[2].plot(h.epoch, h.train_loss, "o-", label="eğitim kaybı"); ax[2].plot(h.epoch, h.val_loss, "s-", label="doğrulama kaybı")
ax[2].set(title="1B CNN öğrenme eğrisi", xlabel="Epok"); ax[2].legend(fontsize=8)
plt.tight_layout(); plt.show()
""")

md("""
**Yorum:** Ağaç modelleri (RF ve XGBoost) en iyi, uygun olmayan 1B CNN en kötü modeldir; RF ile XGBoost arasındaki fark küçüktür (tam deneyde 3 tohum ortalaması RF 0,732, XGB 0,723). Ağaçların sinir ağından üstün olması literatürle uyumludur (Emi-Johnson ve Nkrumah 2025: XGB 0,667 > LR 0,642 > RF 0,630 > DNN 0,579; Grinsztajn ve ark. 2022: ağaç modelleri tablosal veride sinir ağlarından üstündür). Doğal kaymada (acil servis) AUC düşer.

## 4. Kontrollü dağılım kaymaları

Her kayma türü 6 şiddet düzeyinde üretilir (düzey 0 = kayma yok). Model XGBoost; her düzeyde 750 satırlık izleme pencereleri (UCI'de `calib`/`test` havuzları ~2.300 satır olduğu için tam deneyde de 750).
""")

code("""
fm = modeller["XGB"]
gen = S.ShiftGenerator(task, train, test, {"ood_domain": ood})
rng = np.random.default_rng(0)
TURLER = ["covariate", "missing", "noise", "domain", "concept"]
auc_id = M.roc_auc_score(test.target, fm.predict_proba(test))
kayit = []
for tur in TURLER:
    for lvl in range(6):
        for r in range(3):
            W = gen.window(tur, lvl, MON.n_win(task), rng)
            kayit.append({"tür": S.SHIFT_LABEL[tur], "düzey": lvl,
                          "göreli AUC": M.roc_auc_score(W.target, fm.predict_proba(W)) / auc_id})
etki = pd.DataFrame(kayit).groupby(["tür", "düzey"])["göreli AUC"].mean().unstack(0)
ax = etki.plot(marker="o", figsize=(8, 3.8)); ax.axhline(.95, ls="--", c="k", lw=.8)
ax.set(title="Kayma şiddetine göre göreli ROC-AUC (kesikli: %5 bozulma eşiği)", ylabel="AUC(W) / AUC(ID)"); plt.show()
etki.round(3)
""")

md("""
## 5. Etiketsiz izleme sinyalleri ve erken uyarı

İzleme sırasında **etiket kullanılmaz**; sinyaller yalnızca girdilere, model çıktısına ve açıklamalara bakar:

* **Güven/belirsizlik:** güven düşüşü, entropi, BBSD (çıktı dağılımında KS testi), ATC
* **Veri kayması:** PSI, KS, Wasserstein, alan sınıflandırıcısı
* **Açıklama:** SHAP önem kayması, Açıklama Kayması Dedektörü (ESD), açıklama–bağımlılık uyuşmazlığı

Eşikler, dağıtım içi pencerelerde %95 yüzdelik (≈ %5 yanlış alarm) olarak belirlenir. Trafik ışığı, 11 sinyalin sabit ağırlıklı birleşimine göre verilir: dağıtım içi %95 yüzdeliğin altı yeşil, %95–%99 arası sarı, %99 üstü kırmızı. Demo hızlı olsun diye 30 dağıtım içi pencere kullanılır (tam deneyde 100).
""")

code("""
r0 = np.random.default_rng(1000)
NW = MON.n_win(task)  # UCI: 750
ref_idx = r0.choice(len(calib), min(1500, len(calib) // 3), replace=False)
ref = calib.iloc[ref_idx]; rest = calib.drop(index=calib.index[ref_idx]).reset_index(drop=True)
mon = MON.Monitor(fm, ref, calib, 0)
t0 = time.time()
id_sig = pd.DataFrame([mon.signals(rest.sample(n=min(NW, len(rest)), random_state=i), r0) for i in range(30)])
esik = id_sig[MON.SIGNALS].quantile(.95)
mu, sd = id_sig[MON.SIGNALS].mean(), id_sig[MON.SIGNALS].std().replace(0, 1e-9)
def birlesik(sig):  # sabit ağırlıklı birleşim: s(W) = (1/11) Σ sign(z)·log(1+|z|)
    z = (pd.Series(sig)[MON.SIGNALS] - mu) / sd
    return float(np.mean(np.sign(z) * np.log1p(np.abs(z))))
id_s = id_sig.apply(lambda r: birlesik(r.to_dict()), axis=1)
q95, q99 = id_s.quantile(.95), id_s.quantile(.99)
print(f"Eşikler {time.time()-t0:.0f} sn'de belirlendi")
esik.rename(MON.SIGNAL_LABEL).to_frame("%95 eşik").round(4)
""")

code("""
satir = []
for tur in TURLER:
    for lvl in [0, 3, 5]:
        W = gen.window(tur, lvl, MON.n_win(task), rng)
        s = mon.signals(W, rng)
        alarm = {MON.SIGNAL_LABEL[k]: bool(s[k] > esik[k]) for k in MON.SIGNALS}
        z = birlesik(s)
        bozulma = s["perf_auc"] / auc_id < .95
        isik = "KIRMIZI" if z >= q99 else ("SARI" if z >= q95 else "YEŞİL")
        satir.append({"Kayma": S.SHIFT_LABEL[tur], "Düzey": lvl, "Gerçek AUC oranı": s["perf_auc"] / auc_id,
                      "Gerçek bozulma?": "EVET" if bozulma else "hayır", "Alarm sayısı (11)": sum(alarm.values()),
                      "BBSD alarm": alarm["BBSD (çıktı KS)"], "PSI alarm": alarm["PSI"],
                      "Birleşik skor": z, "Trafik ışığı": isik})
pd.DataFrame(satir).round(3)
""")

md("""
**Bu tablo projenin ana bulgusunu küçük ölçekte gösterir:**

* Gürültü ve eksik veri gibi zararlı kaymalarda sinyaller alarm verir ve gerçekten bozulma vardır.
* Kavram kaymasında ($P(Y\\mid X)$ değişir, girdiler aynı kalır) model bozulur, ama hiçbir etiketsiz sinyal bunu göremez.
* Bazı kaymalarda veri kayması sinyalleri (PSI) alarm verir, ama model performansı düşmez: **kayma tespiti zarar tespiti değildir.**

## 6. Tam deneyin sonuçları (3 görev × 3 model × 3 tohum, 16.200 pencere)
""")

code("""
R = C.RESULTS
print(open(C.TABLES / "tablo_yontem_ozeti.md", encoding="utf-8").read())
""")

code("""
from IPython.display import Image, display
for f in ["sekil_model_performans.png", "sekil_yontem_karsilastirma.png", "sekil_bozulma_auroc_isi.png", "sekil_trafik_isigi.png"]:
    display(Image(filename=str(C.FIGURES / f), width=850))
""")

md("""
## Sonuç

* **Model düzeyi (tam deney, 3 tohum):** ACS'de XGBoost en iyi (ACSIncome 0,911 · ACSEmployment 0,894 AUC); UCI'de Random Forest (0,732) XGBoost'u (0,723) az farkla geçti; uygun olmayan 1B CNN küçük/yüksek boyutlu UCI'de geride kaldı (0,671).
* **İzleme düzeyi:** Sinyallerin eşit ağırlıklı ortalaması (bozulma AUROC 0,818) ve BBSD (0,813) en iyi; fark anlamlı değil (p_Holm = 0,71).
* **Negatif sonuçlar:** Kayma türünü öğrenen birleşimler görülmemiş kaymalara genellenemedi (H3 desteklenmedi); açıklama–bağımlılık uyuşmazlığı kavram/kısayol kaymasında bilgi taşımadı (H2 kısmen).
* **Ana mesaj:** Veri kayması sinyalleri bozulma olmayan pencerelerin %36–58'inde alarm veriyor → asıl zorluk zararlı kaymayı zararsız olandan ayırmak.
""")

nb["cells"] = C
nb["metadata"]["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
nbf.write(nb, str(__import__("pathlib").Path(__file__).with_name("proje_demo.ipynb")))
print("proje_demo.ipynb yazıldı")
