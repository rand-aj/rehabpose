# Fizyoterapi ve Rehabilitasyon Bölümü Görüşme Dosyası (REHABPOSE)

> **Hazırlayan:** Rand | **Koordinasyon:** Ömer Hoca & Güray Yılmaz
> **Amaç:** Başvuru kapsamındaki iki üst ekstremite egzersizi için hedef açı dayanakları, güvenlik sınırları, kişiselleştirilmiş ROM onay süreci ve değerlendirme kriterlerinin uzman görüşüyle netleştirilmesi.
> **Kapsam Notu:** Bu sistem klinik tedavi etkinliği ölçen bir tıbbi cihaz değil, egzersiz hareket kalitesinin teknik değerlendirilmesine yönelik bir prototiptir.

---

## 1. Kapsamdaki Hedef Egzersizler (2 Egzersiz)

Başvuru kapsamı doğrultusunda teknik doğrulama yalnızca aşağıdaki iki egzersizle sınırlıdır *(ekstansiyon seçenekleri ayrı egzersiz olarak doğrulanmış gösterilmeyecektir)*:

1. **Dirsek Fleksiyonu (Elbow Flexion)** — Sol / Sağ kol
   - **Kullanılan Eklem Noktaları:** Omuz (`Shoulder`), Dirsek (`Elbow`), El Bileği (`Wrist`).
2. **Omuz Fleksiyonu (Shoulder Flexion)** — Sol / Sağ kol
   - **Kullanılan Eklem Noktaları:** Kalça (`Hip`), Omuz (`Shoulder`), Dirsek (`Elbow`) (gövde–kol açısı).

---

## 2. Hedef Açıların Biyomekanik Dayanakları (Danışma / Onay İçin)

- **Dirsek Fleksiyonu:**
  - Tam ekstansiyon başlangıç açısı ~`160°–180°` (düz kol); fonksiyonel tam fleksiyon hedefi ~`30°–50°` (net `ROM >= 110°–130°`).
- **Omuz Fleksiyonu:**
  - Kol gövde yanında başlangıç ~`0°–25°`; tam fleksiyon yükseltme hedefi ~`150°–170°` (net `ROM >= 125°–145°`).
- **Koşullu Değerlendirme İlkesi:**
  - Hedef açıya ulaşabilen katılımcılarda **Sabit Eşik (Fixed Thresholds)** kullanılır.
  - Hareket kısıtlılığı nedeniyle hedef açıya ulaşamayan katılımcılarda **Kişiselleştirilmiş ROM (Personalized ROM)** kullanılır *(ikisi farklı koşullarda kullanıldığından doğrudan üstünlük karşılaştırması yapılmaz)*.

---

## 3. Güvenlik Sınırları (Safety Limits)

1. **Ağrısız Maksimum Hareket:** Kalibrasyon ve tekrarlar yalnızca katılımcının ağrı ve rahatsızlık hissetmediği sınır içinde yapılır; ağrı durumunda egzersiz derhal durdurulur.
2. **Düşük Görünürlük Koruması:** Eklem görünürlüğü (`Landmark Visibility`) `< 0.65` olduğunda sistem ölçümü durdurur ve hareketi `Incorrect` / `Incomplete` olarak etiketlemez.
3. **Kompansatuar Hareket Sınırları (Form Güvenliği):**
   - Gövde eğilmesi (öne/arkaya/yana) belirli eşiği aştığında form uyarısı verilir.
   - Omuz fleksiyonunda dirseğin erken/aşırı bükülmesi veya karşı tarafa göre aşırı omuz yükselmesi hatalı form olarak işaretlenir.
4. **Hız / Süre Kontrolü:** Aşırı hızlı savurma veya uzun süreli duraklama durumlarında tekrar tamamlanmamış/hatalı sayılır.

---

## 4. Kişiselleştirilmiş ROM Onay Süreci

> [!IMPORTANT]
> Kişiselleştirilmiş ROM hedefi, sistemin kendi başına belirlediği bir klinik öneri değildir; **fizyoterapist onayı zorunludur.**

1. **Kalibrasyon Denemesi:** Katılımcı, seçilen egzersizi ağrısız ulaşabildiği maksimum ROM sınırına kadar gerçekleştirir; sistem ulaşılan açı ve ROM değerlerini kaydeder.
2. **Uzman İncelemesi ve Onayı:** Fizyoterapist kaydedilen değerleri değerlendirir, katılımcı için uygun hedef ROM ve alt/üst kabul sınırlarını onaylar (veya düzeltir).
3. **Profil Kaydı:** Onaylanan kişiselleştirilmiş profil sonraki değerlendirmelerde referans olarak kullanılır; onay olmadan klinik hedef olarak uygulanmaz.

---

## 5. Değerlendirme Kriterleri (3 Durum)

| Sınıf | Canlı Kural Tabanlı Sistem Tanımı | Not |
| :--- | :--- | :--- |
| **Correct** | Hedef ROM'a (Sabit Eşik veya Fizyoterapist Onaylı ROM) ulaşan, kompansatuar hareket içermeyen ve başlangıca dönen tekrar. | RF modelinde de öğrenilen sınıf (`1`). |
| **Incorrect** | Yetersiz ROM veya biyomekanik form ihlali (gövde eğilmesi, omuz yükselmesi, erken dirsek bükülmesi) içeren tamamlanmış tekrar. | RF modelinde de öğrenilen sınıf (`0`). |
| **Incomplete** | Başlatılmış ancak tepe noktasına ulaşmadan dönülen, dönüşü yarıda bırakılan veya zaman aşımına uğrayan tekrar. | RF'de öğrenilmiş sınıf **değildir**; yalnızca canlı sistemde State Machine ile kural tabanlı uyarı olarak ele alınır. |

---

## 6. Fizyoterapi Bölümünden Onay/Görüş İstenen Başlıklar

1. Dirsek ve omuz fleksiyonu için sabit eşik açı/ROM aralıklarının klinik uygunluğu.
2. Kompansatuar hareket (gövde eğilmesi, omuz yükselmesi, dirsek bükülmesi) tolerans sınırları.
3. Kişiselleştirilmiş ROM onay formunun ve katılımcı uygunluk/güvenlik kriterlerinin onaylanması.
4. Gönüllü değerlendirme aşaması için kör (blinded) uzman etiketleme protokolü.
