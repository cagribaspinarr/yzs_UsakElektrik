"""Rota haritası (folium) ve yakınsama grafiği (matplotlib)."""

import os

import folium
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from config import FIGURE_DIR


def route_map(locations, tour, road_path=None):
    """En kısa turu harita üzerinde çizer.

    locations: [{"name", "lat", "lng"}, ...]  (index 0 = depo)
    tour:      ziyaret sırası, ör. [0, 5, 3, ..., 0]
    road_path: Directions API'den gelen gerçek yol noktaları (yoksa düz çizgi)
    """
    center = [sum(l["lat"] for l in locations) / len(locations),
              sum(l["lng"] for l in locations) / len(locations)]
    fmap = folium.Map(location=center, zoom_start=13, tiles="OpenStreetMap")

    # Rota çizgisi
    if road_path:
        folium.PolyLine(road_path, color="#d62728", weight=4, opacity=0.8).add_to(fmap)
    else:
        line = [(locations[i]["lat"], locations[i]["lng"]) for i in tour]
        folium.PolyLine(line, color="#d62728", weight=3, opacity=0.8, dash_array="6").add_to(fmap)

    # Noktalar: ziyaret sırası numarasıyla
    for order, idx in enumerate(tour[:-1]):
        loc = locations[idx]
        if idx == 0:
            folium.Marker(
                [loc["lat"], loc["lng"]],
                tooltip=f"Başlangıç / Bitiş: {loc['name']}",
                icon=folium.Icon(color="green", icon="flash"),
            ).add_to(fmap)
        else:
            folium.Marker(
                [loc["lat"], loc["lng"]],
                tooltip=f"{order}. {loc['name']}",
                icon=folium.DivIcon(html=(
                    f'<div style="background:#1f77b4;color:#fff;border-radius:50%;'
                    f'width:24px;height:24px;line-height:24px;text-align:center;'
                    f'font-weight:bold;font-size:12px;border:2px solid #fff;">{order}</div>'
                )),
            ).add_to(fmap)
    return fmap


def convergence_plot(history, iter_best=None, ylabel="Maliyet", save=True):
    """İterasyonlara göre en kısa mesafe/süre değişimi grafiği."""
    fig, ax = plt.subplots(figsize=(8, 4))
    if iter_best is not None:
        ax.plot(range(1, len(iter_best) + 1), iter_best, color="#9ecae1", linewidth=1,
                label="İterasyonun en iyisi")
    ax.plot(range(1, len(history) + 1), history, color="#d62728", linewidth=2,
            label="Şimdiye kadarki en iyi")
    ax.set_xlabel("İterasyon")
    ax.set_ylabel(ylabel)
    ax.set_title("ACO Yakınsama Grafiği")
    ax.grid(alpha=0.3)
    ax.legend()
    fig.tight_layout()

    if save:
        os.makedirs(FIGURE_DIR, exist_ok=True)
        fig.savefig(os.path.join(FIGURE_DIR, "convergence.png"), dpi=150)
    return fig


def route_plot(locations, tour, save=True):
    """Rotanın basit 2B grafiği (figure/rota.png olarak kaydedilir)."""
    fig, ax = plt.subplots(figsize=(7, 7))
    xs = [locations[i]["lng"] for i in tour]
    ys = [locations[i]["lat"] for i in tour]
    ax.plot(xs, ys, "-o", color="#1f77b4")
    for order, idx in enumerate(tour[:-1]):
        loc = locations[idx]
        label = f"{order}. {loc['name']}" if idx != 0 else f"Depo: {loc['name']}"
        ax.annotate(label, (loc["lng"], loc["lat"]), fontsize=8, xytext=(4, 4),
                    textcoords="offset points")
    ax.plot(locations[0]["lng"], locations[0]["lat"], "s", color="green", markersize=12)
    ax.set_xlabel("Boylam")
    ax.set_ylabel("Enlem")
    ax.set_title("ACO ile Bulunan Rota")
    ax.grid(alpha=0.3)
    fig.tight_layout()

    if save:
        os.makedirs(FIGURE_DIR, exist_ok=True)
        fig.savefig(os.path.join(FIGURE_DIR, "rota.png"), dpi=150)
    return fig
