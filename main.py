"""
Streamlit arayüzü - Uşak Elektrik Arıza Ekibi Rota Optimizasyonu (ACO)

Çalıştırmak için:  streamlit run main.py
"""

import time

import pandas as pd
import streamlit as st
from streamlit_folium import st_folium

from config import ACO_DEFAULTS, DEFAULT_METRIC, get_api_key
from core.ant_algorithm import AntColony
from core.matrix_utils import estimated_matrices, to_dataframe, tour_cost
from data.coordinates import get_locations
from visual.plotting import convergence_plot, route_map, route_plot

st.set_page_config(page_title="ACO Arıza Rotası - Uşak", page_icon="⚡", layout="wide")

st.title("⚡ Uşak Elektrik Arıza Ekibi Rota Optimizasyonu")
st.caption("Senaryo 2 · 15 mahalle · Gerçek yol verisi + Karınca Kolonisi Algoritması (ACO)")


# ------------------------------------------------------------------ veri
SOURCES = {
    "osm": "OpenStreetMap (gerçek yol, ücretsiz)",
    "google": "Google Maps API",
    "estimate": "Tahmini veri (kuş uçuşu)",
}


@st.cache_data(show_spinner="Yol verileri alınıyor...")
def load_data(source_key):
    """Koordinatları ve mesafe/süre matrislerini hazırlar."""
    locations = get_locations()

    if source_key == "osm":
        from core.osm import build_distance_matrix, geocode_locations

        geo = geocode_locations(locations)
        coords = [(g["lat"], g["lng"]) for g in geo]
        distance, duration = build_distance_matrix(coords)
        return geo, distance, duration, "OpenStreetMap / OSRM (gerçek yol verisi)"

    if source_key == "google":
        from core.google_maps import build_distance_matrix, geocode_locations, get_client

        client = get_client(get_api_key())
        geo = geocode_locations(client, locations)
        coords = [(g["lat"], g["lng"]) for g in geo]
        distance, duration = build_distance_matrix(client, coords)
        return geo, distance, duration, "Google Maps API (gerçek yol verisi)"

    # Yedek mod: yaklaşık koordinat + kuş uçuşu tahmini
    geo = [{"name": l["name"], "address": l["address"], "lat": l["approx"][0],
            "lng": l["approx"][1], "formatted_address": "(yaklaşık)"} for l in locations]
    coords = [(g["lat"], g["lng"]) for g in geo]
    distance, duration = estimated_matrices(coords)
    return geo, distance, duration, "Tahmini veri (yaklaşık koordinat, kuş uçuşu)"


api_key = get_api_key()

# ------------------------------------------------------------------ yan menü
with st.sidebar:
    st.header("Ayarlar")
    source_options = ["osm", "google", "estimate"] if api_key else ["osm", "estimate"]
    source_key = st.radio("Veri kaynağı", options=source_options,
                          format_func=lambda k: SOURCES[k],
                          help="OpenStreetMap gerçek yol ağını kullanır ve anahtar gerektirmez. "
                               "Google Maps için faturalandırması açık bir API anahtarı gerekir.")

    metric = st.radio(
        "Optimize edilecek ölçüt",
        options=["duration", "distance"],
        index=0 if DEFAULT_METRIC == "duration" else 1,
        format_func=lambda m: "Süre (dk)" if m == "duration" else "Mesafe (km)",
        help="Senaryo 'minimum sürede' dediği için varsayılan süredir.",
    )

    st.subheader("ACO Parametreleri")
    n_ants = st.slider("Karınca sayısı", 5, 100, ACO_DEFAULTS["n_ants"])
    n_iterations = st.slider("İterasyon sayısı", 10, 500, ACO_DEFAULTS["n_iterations"], step=10)
    alpha = st.slider("α (feromon etkisi)", 0.0, 5.0, ACO_DEFAULTS["alpha"], 0.1)
    beta = st.slider("β (mesafe etkisi)", 0.0, 10.0, ACO_DEFAULTS["beta"], 0.1)
    evaporation = st.slider("Buharlaşma oranı (ρ)", 0.01, 0.99, ACO_DEFAULTS["evaporation"], 0.01)
    q = st.number_input("Q (feromon sabiti)", 1.0, 10000.0, ACO_DEFAULTS["q"])
    seed = st.number_input("Rastgelelik tohumu (seed)", 0, 99999, ACO_DEFAULTS["seed"])

    run = st.button("🐜 Algoritmayı Başlat", type="primary", width="stretch")

try:
    locations, distance, duration, source = load_data(source_key)
except Exception as e:
    st.error(f"{SOURCES[source_key]} verisi alınamadı: {e}")
    if source_key == "google":
        st.info("Soldaki menüden **OpenStreetMap** veri kaynağını seçerek "
                "anahtarsız gerçek yol verisiyle devam edebilirsiniz.")
    st.stop()

names = [l["name"] for l in locations]
matrix = duration if metric == "duration" else distance
unit = "dk" if metric == "duration" else "km"
scale = 1 / 60 if metric == "duration" else 1 / 1000

st.info(f"Veri kaynağı: **{source}**")

# ------------------------------------------------------------------ lokasyonlar
tab_loc, tab_matrix = st.tabs(["📍 Lokasyonlar", "📊 Mesafe / Süre Matrisi"])
with tab_loc:
    df = pd.DataFrame(locations)[["name", "lat", "lng", "formatted_address"]]
    df.columns = ["Lokasyon", "Enlem", "Boylam", "Adres"]
    df.index.name = "No"
    st.dataframe(df, width="stretch")
with tab_matrix:
    st.dataframe(to_dataframe(matrix, names, scale), width="stretch")
    st.caption(f"Birim: {unit}")

# ------------------------------------------------------------------ algoritma
if run:
    colony = AntColony(matrix, n_ants=n_ants, n_iterations=n_iterations, alpha=alpha,
                       beta=beta, evaporation=evaporation, q=q, start=0, seed=int(seed))

    progress = st.progress(0, text="Karıncalar yola çıkıyor...")

    def on_step(it, best):
        progress.progress(it / n_iterations,
                          text=f"İterasyon {it}/{n_iterations} · en iyi: {best * scale:.1f} {unit}")

    t0 = time.time()
    best_tour, best_cost = colony.run(callback=on_step)
    elapsed = time.time() - t0
    progress.empty()

    st.session_state["result"] = {
        "tour": best_tour, "history": colony.history, "iter_best": colony.iter_best,
        "metric": metric, "source_key": source_key, "elapsed": elapsed,
    }

result = st.session_state.get("result")
if result and result["metric"] == metric and result.get("source_key") == source_key:
    tour = result["tour"]
    total_km = tour_cost(tour, distance) / 1000
    total_min = tour_cost(tour, duration) / 60

    st.subheader("Sonuç")
    c1, c2, c3 = st.columns(3)
    c1.metric("Toplam mesafe", f"{total_km:.2f} km")
    c2.metric("Toplam sürüş süresi", f"{total_min:.1f} dk")
    c3.metric("Hesaplama süresi", f"{result['elapsed']:.2f} sn")

    st.markdown("**Ziyaret sırası:** " + " → ".join(names[i] for i in tour))

    col_map, col_chart = st.columns([3, 2])
    with col_map:
        st.markdown("#### 🗺️ En kısa rota")
        road_path = None
        coords = [(l["lat"], l["lng"]) for l in locations]
        if source_key != "estimate":
            try:
                if source_key == "osm":
                    from core.osm import get_route_geometry as osm_route_geometry
                    road_path = osm_route_geometry(coords, tour)
                else:
                    from core.google_maps import get_client, get_route_geometry
                    road_path = get_route_geometry(get_client(api_key), coords, tour)
            except Exception as e:
                st.caption(f"Yol geometrisi alınamadı, düz çizgi gösteriliyor ({e})")
        st_folium(route_map(locations, tour, road_path), height=520, use_container_width=True,
                  returned_objects=[])
    with col_chart:
        st.markdown("#### 📉 İterasyonlara göre en iyi değer")
        history = [h * scale for h in result["history"]]
        iter_best = [h * scale for h in result["iter_best"]]
        st.pyplot(convergence_plot(history, iter_best, ylabel=f"Tur maliyeti ({unit})"))
        route_plot(locations, tour)  # figure/rota.png olarak kaydeder

        steps = pd.DataFrame({
            "Sıra": range(len(tour)),
            "Lokasyon": [names[i] for i in tour],
            f"Önceki noktadan ({unit})": [0.0] + [round(matrix[a, b] * scale, 1)
                                              for a, b in zip(tour[:-1], tour[1:])],
        })
        st.dataframe(steps, hide_index=True, width="stretch")
else:
    st.write("👈 Parametreleri ayarlayıp **Algoritmayı Başlat** butonuna basın.")
