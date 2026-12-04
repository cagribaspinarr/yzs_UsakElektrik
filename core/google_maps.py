"""
Google Maps API işlemleri:
  - Geocoding API      -> adresten gerçek koordinat
  - Distance Matrix API -> araçla (driving) yol mesafesi ve süresi
  - Directions API     -> haritada çizmek için gerçek yol geometrisi

Sonuçlar data/cache/ altına JSON olarak kaydedilir; böylece her
çalıştırmada API kotası harcanmaz.
"""

import json
import os

import googlemaps
import numpy as np

from config import CACHE_DIR


def _cache_path(name):
    os.makedirs(CACHE_DIR, exist_ok=True)
    return os.path.join(CACHE_DIR, name)


def _load_cache(name):
    path = _cache_path(name)
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return None


def _save_cache(name, data):
    with open(_cache_path(name), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def get_client(api_key):
    return googlemaps.Client(key=api_key)


def geocode_locations(client, locations, use_cache=True):
    """Her lokasyonun adresini Geocoding API ile koordinata çevirir.

    Dönen liste: [{"name", "address", "lat", "lng", "formatted_address"}, ...]
    """
    cached = _load_cache("geocode.json") if use_cache else None
    if cached and len(cached) == len(locations):
        return cached

    results = []
    for loc in locations:
        response = client.geocode(loc["address"], region="tr", language="tr")
        if not response:
            raise ValueError(f"Adres bulunamadı: {loc['address']}")
        geo = response[0]["geometry"]["location"]
        results.append({
            "name": loc["name"],
            "address": loc["address"],
            "lat": geo["lat"],
            "lng": geo["lng"],
            "formatted_address": response[0].get("formatted_address", ""),
        })

    _save_cache("geocode.json", results)
    return results


def build_distance_matrix(client, coords, use_cache=True):
    """Distance Matrix API ile NxN mesafe (m) ve süre (sn) matrislerini oluşturur.

    API tek istekte en fazla 100 eleman (origin x destination) kabul ettiği
    için satırlar parçalar halinde istenir.
    """
    n = len(coords)
    cached = _load_cache("distance_matrix.json") if use_cache else None
    if cached and len(cached["distance"]) == n:
        return np.array(cached["distance"], dtype=float), np.array(cached["duration"], dtype=float)

    distance = np.zeros((n, n))
    duration = np.zeros((n, n))

    rows_per_request = max(1, 100 // n)  # 16 lokasyon için 6 satır = 96 eleman
    for start in range(0, n, rows_per_request):
        origins = coords[start:start + rows_per_request]
        response = client.distance_matrix(
            origins=origins,
            destinations=coords,
            mode="driving",
            language="tr",
        )
        for i, row in enumerate(response["rows"]):
            for j, element in enumerate(row["elements"]):
                if element["status"] != "OK":
                    raise ValueError(f"Mesafe alınamadı: {start + i} -> {j} ({element['status']})")
                distance[start + i, j] = element["distance"]["value"]   # metre
                duration[start + i, j] = element["duration"]["value"]   # saniye

    _save_cache("distance_matrix.json", {"distance": distance.tolist(), "duration": duration.tolist()})
    return distance, duration


def get_route_geometry(client, coords, tour):
    """Bulunan turun her ayağı için Directions API'den yol çizgisini alır.

    Dönen değer: [(lat, lng), ...] noktalardan oluşan tek bir liste.
    """
    cache_key = "route_" + "-".join(map(str, tour)) + ".json"
    cached = _load_cache(cache_key)
    if cached:
        return [tuple(p) for p in cached]

    path = []
    for a, b in zip(tour[:-1], tour[1:]):
        legs = client.directions(coords[a], coords[b], mode="driving")
        if not legs:
            path.extend([coords[a], coords[b]])  # yol bulunamazsa düz çizgi
            continue
        polyline = legs[0]["overview_polyline"]["points"]
        path.extend(googlemaps.convert.decode_polyline(polyline))

    path = [(p["lat"], p["lng"]) if isinstance(p, dict) else tuple(p) for p in path]
    _save_cache(cache_key, path)
    return path
