"""
Proje genel ayarları ve ACO parametrelerinin varsayılan değerleri.

Senaryo 2: Elektrik firması Uşak ilinde 15 farklı mahallede aynı anda
arıza bildirimi almıştır. Tek bir teknik ekip, tüm lokasyonları minimum
sürede gezerek müdahale etmelidir.
"""

import os

from dotenv import load_dotenv

load_dotenv()

# --- ACO varsayılan parametreleri (arayüzden de değiştirilebilir) ---
ACO_DEFAULTS = {
    "n_ants": 30,            # her iterasyondaki karınca sayısı
    "n_iterations": 150,     # iterasyon sayısı
    "alpha": 1.0,            # feromonun etkisi
    "beta": 3.0,             # sezgisel bilginin (1/mesafe) etkisi
    "evaporation": 0.4,      # buharlaşma oranı (rho)
    "q": 100.0,              # karıncanın bırakacağı toplam feromon miktarı
    "seed": 42,              # tekrarlanabilir sonuçlar için
}

# Optimize edilecek ölçüt: "duration" (süre, sn) veya "distance" (mesafe, m)
DEFAULT_METRIC = "duration"

# Google Maps sonuçlarının saklandığı önbellek dosyası (her çalıştırmada
# API'yi tekrar çağırmamak için). .gitignore içinde.
CACHE_DIR = os.path.join(os.path.dirname(__file__), "data", "cache")

# Grafiklerin kaydedileceği klasör (.gitignore içinde)
FIGURE_DIR = os.path.join(os.path.dirname(__file__), "figure")


def get_api_key():
    """API anahtarını önce Streamlit secrets'tan, yoksa .env dosyasından okur."""
    try:
        import streamlit as st

        if "GOOGLE_MAPS_API_KEY" in st.secrets:
            return st.secrets["GOOGLE_MAPS_API_KEY"]
    except Exception:
        # streamlit yoksa veya secrets.toml bulunamazsa .env'e bak
        pass
    return os.getenv("GOOGLE_MAPS_API_KEY")
