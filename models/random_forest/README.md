# 3B Random Forest Modeli (IntelliRehabDS)

## Genel Bakış
Bu dizin, **IntelliRehabDS** veri kümesindeki 3 boyutlu Kinect v2 iskelet verileri kullanılarak rehabilitasyon hareket kalitesini ikili (`Correct` / `Incorrect`) olarak sınıflandırmak üzere eğitilmiş Random Forest modelini içermektedir.

> **Kapsam Notu:** Bu 3B model, canlı 2B MediaPipe tabanlı kural motoru prototipinden bağımsız olarak geliştirilmiş ve değerlendirilmiştir; 2B web kamerası verilerine doğrudan uygulanmaz.

## Veri Kümesi ve Katılımcı Bazlı Ayrım
- **Kaynak:** `SkeletonData/SkeletonData/Simplified` (kare başına 25 eklem noktası, 3B koordinatlar)
- **Hedef Egzersizler:** Dirsek Fleksiyonu (`0`: sağ, `1`: sol) ve Omuz Fleksiyonu (`2`: sağ, `3`: sol)
- **Kullanılabilir Kayıtlar:** `1.229` etiketli tekrar (`2` istisnai/belirsiz `label=3` kaydı hariç tutulmuştur)
- **Katılımcılar:** Toplam `30` katılımcı, veri sızıntısını önlemek için **sıfır çakışma** ile kişi bazlı ayrılmıştır:
  - **Eğitim Kümesi:** `20` katılımcı (`921` kayıt: `624` Correct, `297` Incorrect)
  - **Test Kümesi:** `10` katılımcı (`308` kayıt: `264` Correct, `44` Incorrect)

## Eğitim ve Hiperparametre Ayarlama
- **Ön İşleme ve Ayarlama:** Test kümesine hiçbir veri sızıntısı olmaması için yalnızca eğitim kümesi içinde, katılımcı kimliğine (`subject_id`) göre gruplanmış `GroupKFold(n_splits=5)` çapraz doğrulaması ile yapılmıştır.
- **En İyi Çapraz Doğrulama Macro-F1 (Eğitim):** `0.9298` (`n_estimators=300`, `min_samples_leaf=2`, `max_features='sqrt'`, `class_weight='balanced'`)

## Bağımsız Test Kümesi Sonuçları

| Model / Referans | Doğruluk (Accuracy) | Macro-F1 | Correct F1 | Incorrect F1 |
| :--- | :---: | :---: | :---: | :---: |
| **Random Forest (3B)** | `0.8864` | **`0.7403`** | `0.9351` | `0.5455` |
| **Çoğunluk Sınıfı Referansı (Majority Class)** | `0.8571` | `0.4615` | `0.9231` | `0.0000` |
| **Kural Tabanlı 3B Referans** *(eğitimde ayarlandı)* | `0.9026` | `0.7798` | `0.9442` | `0.6154` |

**Random Forest Karışıklık Matrisi (Confusion Matrix)** (`satırlar = gerçek [Correct, Incorrect]`, `sütunlar = tahmin`):
```text
[[252,  12],
 [ 23,  21]]
```

## Deneyin Yeniden Üretilmesi
Modeli yeniden eğitmek ve aynı metrikler ile çıktıları (`trained/random_forest.joblib` ve `metadata/model_metadata.json`) üretmek için:

```powershell
cd Server
.\.venv\Scripts\python.exe train_rf.py
```
