# ⚡ ACO ile Elektrik Arıza Ekibi Rota Optimizasyonu (Uşak)

Karınca Kolonisi Algoritması (Ant Colony Optimization) ve gerçek yol verisi (OpenStreetMap / Google Maps) kullanarak, bir elektrik arıza ekibinin Uşak'ta 15 farklı mahalleyi **en kısa sürede** gezip merkeze dönmesini sağlayan rotayı bulan proje.

## Senaryo

> **Senaryo 2:** Elektrik firması, Uşak ilinde 15 farklı mahallede aynı anda arıza bildirimi almıştır. Tek bir teknik ekip, tüm lokasyonları minimum sürede gezerek müdahale etmelidir.

Ekip, OEDAŞ Uşak İl Müdürlüğü'nden çıkar, aşağıdaki 15 mahalleyi birer kez ziyaret eder ve başladığı yere döner:

Kemalöz · Fevzi Çakmak · Elmalıdere · Atatürk · Cumhuriyet · İslice · Dikilitaş · Ünalan · Durak · Kurtuluş · Bölme · Karaağaç · Köme · Aybey · Mehmet Akif Ersoy

Problem bir **Gezgin Satıcı Problemi (TSP)** olarak modellenmiştir. Senaryoda "minimum süre" istendiği için varsayılan olarak **sürüş süresi** optimize edilir; arayüzden **mesafe** de seçilebilir.

## Kullanılan Yöntemler

| Adım | Yöntem |
|---|---|
| Koordinatlar | OpenStreetMap **Nominatim** veya Google Maps **Geocoding API** (adres → enlem/boylam) |
| Mesafe matrisi | **OSRM Table** veya Google Maps **Distance Matrix API** (araçla, mesafe + süre) |
| Harita üzerindeki yol | **OSRM Route** veya Google Maps **Directions API** (gerçek yol geometrisi) |
| Optimizasyon | **Ant System** + elitist feromon güncellemesi |
| Arayüz | **Streamlit** + Folium harita + Matplotlib grafik |

### ACO nasıl çalışıyor?

1. Her karınca depodan başlar; bir sonraki noktayı olasılıkla seçer:
   `P(i,j) = τ(i,j)^α · η(i,j)^β / Σ(ziyaret edilmemişler)`, burada `η = 1 / maliyet`.
2. Tüm karıncalar turunu bitirince feromon buharlaşır: `τ ← (1 − ρ) · τ`.
3. Her karınca geçtiği kenarlara `Q / tur_maliyeti` kadar feromon bırakır.
4. O ana kadarki en iyi tur ek feromon alır (elitist strateji).
5. İterasyonlar boyunca en iyi tur ve maliyet kaydedilir (yakınsama grafiği).

| Parametre | Açıklama | Varsayılan |
|---|---|---|
| Karınca sayısı | Her iterasyondaki karınca sayısı | 30 |
| İterasyon sayısı | Toplam döngü | 150 |
| α | Feromonun etkisi | 1.0 |
| β | Sezgisel bilginin (1/maliyet) etkisi | 3.0 |
| ρ | Buharlaşma oranı | 0.4 |
| Q | Feromon sabiti | 100 |

Varsayılanlar `config.py` içindedir; arayüzden de değiştirilebilir.

## Proje Yapısı

```
yzs_UsakElektrik/
├── main.py                      # Streamlit ana uygulama
├── config.py                    # ACO parametreleri ve API anahtarı okuma
├── aco_yol_optimizasyonu.ipynb  # Adım adım açıklamalı notebook
├── requirements.txt
├── .env.example                 # .env şablonu (gerçek anahtar yok)
├── data/
│   └── coordinates.py           # Depo + 15 mahalle adresleri
├── core/
│   ├── osm.py                   # Nominatim + OSRM (ücretsiz, anahtarsız)
│   ├── google_maps.py           # Geocoding, Distance Matrix, Directions
│   ├── haversine.py             # Kuş uçuşu mesafe
│   ├── matrix_utils.py          # Matris yardımcıları
│   └── ant_algorithm.py         # ACO algoritması
├── visual/
│   └── plotting.py              # Harita ve yakınsama grafikleri
├── .streamlit/
│   └── secrets.toml.example     # secrets.toml şablonu
└── figure/                      # Üretilen grafikler (git'e eklenmez)
```

## Kurulum

```bash
git clone https://github.com/cagribaspinarr/yzs_UsakElektrik.git
cd yzs_UsakElektrik
python -m venv .venv
# Windows: .venv\Scripts\activate   |   Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
```

### Veri kaynağı

Sol menüdeki **Veri kaynağı** seçeneğiyle üç kaynaktan biri seçilir:

| Kaynak | Açıklama | Gereken |
|---|---|---|
| **OpenStreetMap** (varsayılan) | Nominatim + OSRM ile gerçek yol mesafesi ve süresi | Hiçbir şey (anahtar / kart yok) |
| **Google Maps API** | Google'ın yol verisi | Faturalandırması açık API anahtarı |
| **Tahmini veri** | Yaklaşık koordinat + kuş uçuşu (×1.3 yol katsayısı, 30 km/sa) | Hiçbir şey (internet de gerekmez) |

OpenStreetMap kaynağı ücretsiz genel sunucuları kullanır; Nominatim saniyede en fazla 1 istek kabul ettiği için ilk çalıştırmada koordinatların alınması ~20 sn sürer, sonra önbellekten gelir.

### Google Maps API anahtarı (isteğe bağlı)

1. [Google Cloud Console](https://console.cloud.google.com/)'da bir proje açın ve **Geocoding API**, **Distance Matrix API**, **Directions API** servislerini etkinleştirin.
2. Bir API anahtarı oluşturun.
3. `.env.example` dosyasını `.env` olarak kopyalayıp anahtarı yazın:
   ```
   GOOGLE_MAPS_API_KEY=anahtariniz
   ```
   veya `.streamlit/secrets.toml.example` dosyasını `.streamlit/secrets.toml` olarak kopyalayın.

`.env` ve `secrets.toml` dosyaları `.gitignore` içindedir, repoya yüklenmez.

> Google, Distance Matrix ve Directions API'lerini "eski" (legacy) sınıfına aldı; yeni açılan projelerde bu servisler etkinleştirilemeyebilir. Bu durumda OpenStreetMap kaynağını kullanın.

API anahtarı yoksa Google seçeneği menüde görünmez; OpenStreetMap ve tahmini veri kullanılabilir.

## Çalıştırma

```bash
streamlit run main.py
# streamlit komutu bulunamazsa: python -m streamlit run main.py
```

Arayüzde:
- Sol menüden veri kaynağı, ölçüt (süre / mesafe) ve ACO parametreleri seçilir,
- **Algoritmayı Başlat** ile çalıştırılır,
- En kısa rota harita üzerinde numaralı olarak çizilir,
- İterasyonlara göre en iyi değerin değişimi grafikle gösterilir,
- Lokasyonlar ve mesafe/süre matrisi tablolardan incelenebilir.

Notebook için: `jupyter notebook aco_yol_optimizasyonu.ipynb`

Servislerden alınan veriler `data/cache/` altına kaydedilir; aynı veri için servisler tekrar çağrılmaz. Güncel veri almak için bu klasörü silmeniz yeterlidir.
