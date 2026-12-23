# 3B Random Forest Modeli (IntelliRehabDS)

## Genel Bakış
Bu dizin, **IntelliRehabDS** veri kümesindeki 3 boyutlu Kinect v2 iskelet verileri kullanılarak rehabilitasyon hareket kalitesini ikili (`Correct` / `Incorrect`) olarak sınıflandırmak üzere eğitilmiş Random Forest modelini içermektedir.

> **Kapsam Notu:** Bu 3B model, canlı 2B MediaPipe tabanlı kural motoru prototipinden bağımsız olarak geliştirilmiş ve değerlendirilmiştir; 2B web kamerası verilerine doğrudan uygulanmaz.

## Veri Kümesi ve Katılımcı Bazlı Ayrım (20 / 9)
- **Kaynak:** `SkeletonData/SkeletonData/Simplified` (kare başına 25 eklem noktası, 3B koordinatlar)
- **Hedef Egzersizler:** Dirsek Fleksiyonu (`0`: sağ, `1`: sol) ve Omuz Fleksiyonu (`2`: sağ, `3`: sol)
- **Hariç Tutulanlar:** `2` istisnai/belirsiz `label=3` kaydı ve yalnızca 1 geçerli kaydı kalan katılımcı **`202`** hariç tutulmuştur.
- **Kullanılabilir Kayıtlar:** `1.228` etiketli tekrar (`888` Correct, `340` Incorrect)
- **Katılımcılar:** Toplam `29` katılımcı (`14` sağlıklı, `15` hasta), veri sızıntısını önlemek için **sıfır çakışma** ile kişi bazlı ve dengeli olarak ayrılmıştır:
  - **Eğitim Kümesi:** `20` katılımcı (`829` kayıt: `610` Correct [%73.6], `219` Incorrect [%26.4])
  - **Test Kümesi:** `9` katılımcı (`399` kayıt: `278` Correct [%69.7], `121` Incorrect [%30.3])

## Eğitim ve Hiperparametre Ayarlama
- **Ön İşleme ve Ayarlama:** Test kümesine hiçbir veri sızıntısı olmaması için yalnızca eğitim kümesi içinde, katılımcı kimliğine (`subject_id`) göre gruplanmış `GroupKFold(n_splits=5)` çapraz doğrulaması ile yapılmıştır.
- **En İyi Çapraz Doğrulama Macro-F1 (Eğitim):** `0.7949` (`n_estimators=200`, `max_depth=None`, `min_samples_leaf=1`, `max_features='sqrt'`, `class_weight=None`)

## Bağımsız Test Kümesi Sonuçları (`n = 399`, `9` katılımcı)

| Model / Referans | Doğruluk (Accuracy) | Macro-F1 | Correct F1 | Incorrect F1 |
| :--- | :---: | :---: | :---: | :---: |
| **Random Forest (3B)** | `0.9098` | **`0.8956`** | `0.9341` | `0.8571` |
| **Çoğunluk Sınıfı Referansı (Majority Class)** | `0.6967` | `0.4106` | `0.8213` | `0.0000` |
| **Kural Tabanlı 3B Referans** *(eğitimde ayarlandı)* | `0.9173` | `0.9041` | `0.9397` | `0.8685` |

**Random Forest Karışıklık Matrisi (Confusion Matrix)** (`satırlar = gerçek [Correct, Incorrect]`, `sütunlar = tahmin`):
```text
[[255,  23],
 [ 13, 108]]
```

## Deneyin Yeniden Üretilmesi
Modeli yeniden eğitmek ve aynı metrikler ile çıktıları (`trained/random_forest.joblib` ve `metadata/model_metadata.json`) üretmek için:

```powershell
cd Server
.\.venv\Scripts\python.exe train_rf.py
```
