# 🌫️ Hava Kalitesi Tahmini — Pekin PM2.5 Sınıflandırması

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/ML-scikit--learn-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white" alt="scikit-learn" />
  <img src="https://img.shields.io/badge/Model-Random%20Forest%20vs%20KNN-2ecc71?style=for-the-badge" alt="Models" />
  <img src="https://img.shields.io/badge/Veri-pandas%20%2F%20NumPy-150458?style=for-the-badge&logo=pandas&logoColor=white" alt="pandas / NumPy" />
  <img src="https://img.shields.io/badge/Grafik-Matplotlib%20%2F%20Seaborn-11557C?style=for-the-badge" alt="Matplotlib / Seaborn" />
  <img src="https://img.shields.io/badge/Veri%20Seti-UCI%20Beijing%20PM2.5-4285F4?style=for-the-badge" alt="UCI Dataset" />
</p>

> Sadece hava durumu verisiyle (**sıcaklık, basınç, rüzgar, çiy noktası...**) havadaki **PM2.5** kirlilik seviyesini tahmin eden, **Random Forest** ve **KNN** modellerini kıyaslayan uçtan uca bir makine öğrenmesi projesi.

<p align="center">
  <img src="images/01-kapak.png" alt="Hava Kalitesi Tahmini" width="90%">
</p>

---

## 📋 Proje Hakkında

Bu proje, gelecekteki **meteorolojik şartlara** bakarak havadaki **PM2.5** (insan sağlığına zararlı ince toz partikülleri) kirlilik seviyesini önceden **sınıflandırmayı** amaçlar. Yani şu soruya makine öğrenmesiyle yanıt verir:

> *"Yarın hava 15 °C, basınç 1010 mb ve rüzgar kuzeybatıdan esecekse, hava kirliliği hangi seviyede olur?"*

Kritik metodolojik tercih: model **asla PM2.5'in kendisini görmez**. Sınıf zaten PM2.5'ten üretildiği için, PM2.5'i modele girdi olarak vermek **data leakage** (kopya çekmek) olurdu. Bunun yerine model, yalnızca hava durumu şartlarından zorlu ve **gerçekçi** bir tahmin yapmaya zorlanır.

- **Dil**: Python 3.10+
- **Makine Öğrenmesi**: Scikit-Learn — Random Forest & K-Nearest Neighbors
- **Veri İşleme**: pandas, NumPy
- **Görselleştirme**: Matplotlib, Seaborn
- **Sunum**: python-pptx (sonuçlardan otomatik `.pptx` üretir)
- **Veri Kaynağı**: UCI Machine Learning Repository — Beijing PM2.5 (`requests` ile otomatik indirilir)

**Uçtan uca akış:** `veriyi indir → temizle → PM2.5'i sınıfa çevir → PM2.5'i çıkar → train/test böl → ölçekle → RF & KNN eğit → değerlendir → grafik + sunum üret`

**Ekip:** Burak Yücel · Gürkan Gürdal · Yusuf Batuhan Akpınar · İbrahim Doğan

---

## 🎯 Amaç & Yaklaşım

<p align="center">
  <img src="images/02-hedef-yaklasim.png" alt="Hedef ve Yaklaşım" width="90%">
</p>

- **Sınıflandırma** seçildi (kümeleme değil) — "tahmin" kavramına daha uygun ve metrikleri (accuracy, F1) çok daha net.
- **Random Forest + KNN** ikilisi seçildi — kavramsal olarak tamamen zıt çalışırlar (ağaç ensemble'ı ↔ mesafe tabanlı).
- **İki ölçek paralel** çalıştırıldı: detaylı **8 sınıflı** ve klasik **4 sınıflı** ("İyi / Orta / Kötü / Tehlikeli").

---

## 🗂️ Veri Seti — Pekin PM2.5

**Kaynak:** UCI Machine Learning Repository, *"Beijing PM2.5 Data"* (2010–2014) · ABD Büyükelçiliği ölçüm istasyonu.

<p align="center">
  <img src="images/03-veri-seti.png" alt="Veri Seti — Pekin PM2.5" width="90%">
</p>

- **43.824** ham satır = 5 yıl × 365 gün × 24 saat (saatlik ölçüm)
- **2.067** satır (PM2.5 sensörü bozuk → NaN) silindi → **41.757** satır kaldı
- PM2.5 aralığı: **0–994 μg/m³** (8 sınıflı bir ölçek için yeterince geniş)

| Sütun | Anlamı |
|---|---|
| `pm2.5` | Havadaki ince toz miktarı (μg/m³) — **kirlilik göstergesi, hedef** |
| `TEMP` | Sıcaklık (-19 … +42 °C) |
| `PRES` | Atmosfer basıncı (991–1046 mb) |
| `DEWP` | Çiy noktası |
| `Iws` | Kümülatif rüzgar hızı |
| `Is` / `Ir` | Kümülatif kar / yağmur saatleri |
| `cbwd` | Rüzgar yönü (NW / SE / NE / cv — kategorik) |
| `year, month, day, hour` | Tarih bilgisi |

<p align="center">
  <img src="images/04-veri-sutunlari.png" alt="Veri Setindeki Sütunlar" width="90%">
</p>

---

## 🧹 Veri Ön İşleme (6 Adım)

Ham veri modele doğrudan verilemez. Yapılan adımlar:

<p align="center">
  <img src="images/05-on-isleme.png" alt="Veri Ön İşleme — 6 Adım" width="90%">
</p>

1. **Eksik PM2.5 silindi** — 2.067 NaN satır `dropna()` ile atıldı (hedefi olmayan satır işe yaramaz).
2. **PM2.5 → Sınıf etiketi** — sürekli PM2.5 değeri 8 (veya 4) AQI kutusundan birine `pd.cut` ile atandı.
3. **PM2.5 sütunu çıkarıldı** — data leakage'ı önlemek için model PM2.5'i **girdi olarak görmez**.
4. **One-Hot Encoding** — `cbwd` rüzgar yönü ikili sütunlara açıldı (`drop_first=True`, NE referans).
5. **Train/Test ayrımı** — %80 / %20, `stratify=y` ile sınıf oranları korundu (33.405 / 8.352 satır).
6. **StandardScaler** — tüm sayısal sütunlar ortalama 0, std 1'e çekildi (KNN gibi mesafe algoritmaları için kritik).

> Modele giren özellikler: `month, hour, DEWP, TEMP, PRES, Iws, Is, Ir` + one-hot kodlanmış `cbwd`.

### PM2.5 Sayısı → 8 Sınıf Etiketi

EPA AQI ölçeğinin alt-bölünmüş versiyonu. Örnek: `PM2.5 = 87.3` → **Sınıf 4 (Hassas Sağlıksız)**.

<p align="center">
  <img src="images/06-8sinif-etiket.png" alt="PM2.5 → 8 Sınıf Etiketi" width="90%">
</p>

| Sınıf | Etiket | PM2.5 Aralığı | Veri % |
|:---:|---|:---:|:---:|
| 0 | Çok İyi | 0 – 12 | 6.73 % |
| 1 | İyi | 12 – 25 | 14.70 % |
| 2 | Orta-Düşük | 25 – 35 | 7.00 % |
| 3 | Orta-Yüksek | 35 – 55 | 11.99 % |
| 4 | Hassas Sağlıksız | 55 – 90 | 17.83 % |
| 5 | Sağlıksız | 90 – 150 | 19.98 % |
| 6 | Çok Sağlıksız | 150 – 250 | 14.38 % |
| 7 | Tehlikeli | 250 + | 7.40 % |

### ⚠️ Kritik Karar — Data Leakage

<p align="center">
  <img src="images/07-data-leakage.png" alt="Kritik Karar — Data Leakage" width="90%">
</p>

Sınıf zaten PM2.5'ten üretildi. Eğer modele PM2.5'i de verirsek **%100 accuracy** çıkar — ama bu "öğrenme" değil, **kopyadır**. Çoğu literatür çalışması PM2.5/PM10/CO'yu feature olarak kullandığı için %95–100 raporlar. Biz bilinçli olarak sadece meteorolojik veriyi verdik → **düşük ama gerçekçi** bir tahmin problemi.

---

## 🤖 Kullanılan Modeller

### 🌲 Random Forest (Rastgele Orman)

200 farklı karar ağacı üretilir; her biri verinin farklı kısmını görür. Tahminde **çoğunluk hangi sınıfı söylerse o** kazanır — tek ağaca göre çok daha sağlam.

<p align="center">
  <img src="images/08-random-forest.png" alt="Algoritma 1 — Random Forest" width="90%">
</p>

```python
RandomForestClassifier(
    n_estimators=200,           # 200 ağaç
    max_depth=None,             # ağaçlar tam büyüsün
    class_weight="balanced",    # az olan sınıflara daha çok önem ver
    random_state=42,
    n_jobs=-1,
)
```

### 📍 KNN (K-Nearest Neighbors)

Aslında "eğitim" yoktur — model veriyi ezberler. Yeni bir gün geldiğinde **en yakın 15 komşusunu** bulur ve *"geçmişte buna benzer havalarda ne olmuştu?"* mantığıyla çoğunluğun sınıfını söyler.

<p align="center">
  <img src="images/09-knn.png" alt="Algoritma 2 — KNN" width="90%">
</p>

```python
KNeighborsClassifier(
    n_neighbors=15,             # en yakın 15 komşuya bak
    weights="distance",         # uzak komşular daha az etkili
    n_jobs=-1,
)
```

> Her iki model de `Pipeline([StandardScaler → clf])` içinde çalışır.

---

## 📊 Sonuçlar

Test seti: **8.352 satır** (modelin hiç görmediği veri).

### 8 Sınıflı Deney

| Model | Accuracy | Macro-F1 | Doğru / Toplam |
|---|:---:|:---:|:---:|
| 🏆 **Random Forest** | **0.504** | **0.490** | 4.207 / 8.352 |
| KNN | 0.438 | 0.425 | 3.659 / 8.352 |

> **"%50 az değil mi?"** — Değil. 8 sınıf var; tamamen rastgele seçsen **%12.5** çıkardın. RF onun **4 katı** isabet etti — üstelik sadece meteorolojiyle.

<p align="center">
  <img src="outputs/comparison_bar_8class.png" alt="8 Sınıflı Model Karşılaştırması" width="60%">
</p>

<p align="center">
  <img src="outputs/confusion_matrix_random_forest_8class.png" alt="Confusion Matrix — Random Forest (8 sınıf)" width="48%">
  <img src="outputs/confusion_matrix_knn_8class.png" alt="Confusion Matrix — KNN (8 sınıf)" width="48%">
  <br/>
  <em>Confusion Matrix — Random Forest (sol) vs KNN (sağ), 8 sınıf</em>
</p>

Köşegen = doğru tahminler. Model **bitişik sınıfları** (Orta-Düşük ↔ Orta-Yüksek) sık karıştırır, uçtaki sınıfları (Çok İyi, Tehlikeli) daha iyi ayırır — bu beklenen bir davranış.

### 4 Sınıflı Deney

Klasik 4'lü ölçek (İyi / Orta / Kötü / Tehlikeli):

| Model | Accuracy | Macro-F1 | Doğru / Toplam |
|---|:---:|:---:|:---:|
| 🏆 **Random Forest** | **0.693** | **0.671** | 5.789 / 8.352 |
| KNN | 0.646 | 0.611 | 5.395 / 8.352 |

<p align="center">
  <img src="outputs/comparison_bar_4class.png" alt="4 Sınıflı Model Karşılaştırması" width="60%">
</p>

<p align="center">
  <img src="outputs/confusion_matrix_random_forest_4class.png" alt="Confusion Matrix — Random Forest (4 sınıf)" width="48%">
  <img src="outputs/confusion_matrix_knn_4class.png" alt="Confusion Matrix — KNN (4 sınıf)" width="48%">
  <br/>
  <em>Confusion Matrix — Random Forest (sol) vs KNN (sağ), 4 sınıf</em>
</p>

### 8 Sınıf vs 4 Sınıf — Niye Yükseldi?

<p align="center">
  <img src="images/14-8vs4-karsilastirma.png" alt="8 Sınıf vs 4 Sınıf" width="90%">
</p>

| Metrik | 8 Sınıf | 4 Sınıf | Değişim |
|---|:---:|:---:|:---:|
| Random Forest Accuracy | 0.504 | **0.693** | **+19 puan** |
| Random Forest Macro-F1 | 0.490 | **0.671** | +18 puan |
| KNN Accuracy | 0.438 | **0.646** | +21 puan |
| KNN Macro-F1 | 0.425 | **0.611** | +19 puan |

Sınıf sayısı azalınca komşu kategoriler birleşti, problem kolaylaştı → tüm skorlar yükseldi. Random Forest yine kazandı ama KNN ile arası daraldı (8 sınıfta 6.6 puan, 4 sınıfta 4.7 puan).

---

## 📚 Literatür Karşılaştırması

<p align="center">
  <img src="images/15-literatur.png" alt="Literatür Karşılaştırması" width="90%">
</p>

| Çalışma | Veri Tipi | Sınıf | RF Accuracy |
|---|---|:---:|:---:|
| Isfahan, İran (Nature 2024) | PM2.5 + diğer kirleticiler | 4 | %86.1 |
| ABD county-level AQI | AQI feature'ları | 6 | %94.2 |
| Genel AQI çalışmaları | Birden çok kirletici | 4–5 | %90–100 |
| **Ho Chi Minh (Vietnam)** | **Sadece meteoroloji** | 4 | **%74** |
| **Bizim 4 sınıflı RF** | **Sadece meteoroloji** | 4 | **%69** |
| **Bizim 8 sınıflı RF** | **Sadece meteoroloji** | 8 | %50 |

**Kilit fark:** Diğerleri PM2.5'in kendisini (veya PM10/CO/NO2) feature olarak kullanıyor — ama AQI zaten bunlardan hesaplanan bir formül, yani **data leakage**. Sadece meteorolojiyle çözen Vietnam çalışması **%74** almış; bizim 4 sınıflı sonucumuz **%69** — bunun komşusu. Yani sonuçlarımız *sadece-meteoroloji* yaklaşımlarıyla **tutarlı**.

---

## 🏆 Neden Random Forest Kazandı?

<p align="center">
  <img src="images/16-neden-rf-kazandi.png" alt="Niye Random Forest Kazandı?" width="90%">
</p>

1. **Doğrusal olmayan ilişkileri yakalar** — *"Sıcaklık DÜŞÜK **ve aynı zamanda** rüzgar YOK ise kirlilik patlar"* gibi bileşik kuralları öğrenir; KNN sadece toplam mesafeye bakar.
2. **Özelliklerin önemini ayırt eder** — "saat" çok önemliyken "yağmur saati" değildir; RF her özelliğin katkısını öğrenir, KNN hepsini eşit görür.
3. **200 ağaç vs 15 komşu** — 200 ağacın oylaması, 15 komşununkinden çok daha sağlamdır.

---

## 🚀 Kurulum & Çalıştırma

### Gereksinimler
- **Python 3.10+**

### 1) Depoyu klonlayın
```bash
git clone https://github.com/BurakYucelPY/AirQualityPrediction.git
cd AirQualityPrediction
```

### 2) Bağımlılıkları kurun
```bash
pip install -r requirements.txt
```

### 3) Çalıştırın
```bash
python main.py 8        # 8 sınıflı deney (varsayılan)
python main.py 4        # 4 sınıflı deney
python build_pptx.py    # sunum.pptx'i yeniden üret
```

> Veri seti yoksa **otomatik olarak** UCI'dan indirilir (`download_data()` — [main.py](main.py)). İnternet erişimi engelliyse, CSV elle indirilip `data/PRSA_data.csv` konumuna konabilir. Her çalıştırma sonuçları `outputs/results.txt` dosyasına **ekler** (üzerine yazmaz) ve confusion matrix + karşılaştırma grafiklerini `outputs/` altına PNG olarak kaydeder.

---

## 📁 Proje Yapısı

```
AirQualityPrediction/
├── main.py                  # Ana script — indir, işle, RF & KNN eğit, grafik + metrik üret
├── build_pptx.py            # Sonuçlardan otomatik PowerPoint sunumu üretir
├── requirements.txt         # Bağımlılıklar
├── sunum.pptx               # (python build_pptx.py ile üretilir, repoda tutulmaz)
├── data/
│   └── PRSA_data.csv        # UCI Beijing PM2.5 (otomatik indirilir)
├── outputs/                 # Üretilen çıktılar
│   ├── results.txt          # Her çalıştırmada eklenen metrikler
│   ├── comparison_bar_8class.png
│   ├── comparison_bar_4class.png
│   ├── confusion_matrix_random_forest_8class.png
│   ├── confusion_matrix_knn_8class.png
│   ├── confusion_matrix_random_forest_4class.png
│   └── confusion_matrix_knn_4class.png
├── images/                  # README ekran görüntüleri (sunum slaytları)
└── README.md
```

---

## 📈 Olası İyileştirmeler

<p align="center">
  <img src="images/17-sonuc-ozet.png" alt="Tek Cümlelik Özet ve Olası İyileştirmeler" width="90%">
</p>

| İyileştirme | Beklenen Etki |
|---|---|
| **Lag features** (bir önceki saatin PM2.5'i) | Accuracy %85+ — ama "tahminden çok hafıza", pedagojik olarak tartışmalı |
| **SMOTE** (az sınıflar için sentetik örnekleme) | Macro-F1 ~+5 puan |
| **PM10, CO, NO2** ekleme | Accuracy %85+ (Beijing PRSA setinde yok) |
| **XGBoost / LightGBM** | Random Forest'a göre +5–10 puan |

> **Tek cümlelik sonuç:** Pekin'in 5 yıllık hava durumu verisinden — sadece sıcaklık-basınç-rüzgar gibi meteorolojik bilgileri kullanarak — PM2.5 hava kalitesi seviyesini sınıflandırdık; **Random Forest hem 8 hem 4 sınıflı senaryoda KNN'den daha başarılı** tahmin yaptı (4 sınıfta %69 vs %65, 8 sınıfta %50 vs %44) ve sonuçlarımız sadece meteorolojiye dayanan literatürle (Vietnam %74) **tutarlı** çıktı.

---

<p align="center">
  Made with 🌫️ by
  <a href="https://github.com/BurakYucelPY">Burak Yücel</a> ·
  <a href="https://github.com/GurkanGurdal">Gürkan Gürdal</a> ·
  <a href="https://github.com/Yusuf-Batuhan-Akpinar">Yusuf Batuhan Akpınar</a> ·
  İbrahim Doğan
</p>
