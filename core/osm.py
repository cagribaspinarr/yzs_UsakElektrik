"""
OpenStreetMap tabanlı ücretsiz servisler (API anahtarı veya kredi kartı gerekmez):
  - Nominatim -> adresten gerçek koordinat
  - OSRM      -> araçla (driving) gerçek yol mesafesi/süresi ve yol geometrisi

core/google_maps.py ile aynı biçimde veri döndürür; uygulamanın geri kalanı
hangi servisin kullanıldığını bilmek zorunda değildir.

Sonuçlar data/cache/ altına JSON olarak kaydedilir; servisler her çalıştırmada
tekrar çağrılmaz (Nominatim saniyede en fazla 1 istek kabul eder).
"""

import json
import os
import ssl
import time
import urllib.parse
import urllib.request

import certifi
import numpy as np

from config import CACHE_DIR

NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
OSRM_URLS = [
    "https://router.project-osrm.org",
    "https://routing.openstreetmap.de/routed-car",  # yedek sunucu
]
HEADERS = {"User-Agent": "aco-route-demo/1.0"}

# Sertifikalar certifi paketinin güncel listesiyle doğrulanır. Windows'un
# sertifika deposundaki eski kayıtlar bazı sunucularda doğrulama hatası veriyor.
_SSL_CONTEXT = ssl.create_default_context(cafile=certifi.where())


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


def _get_json(url):
    request = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(request, timeout=30, context=_SSL_CONTEXT) as response:
        return json.load(response)


def _osrm(service, coords, params):
    """OSRM'e istek atar; ilk sunucu cevap vermezse yedeğini dener."""
    points = ";".join(f"{lng},{lat}" for lat, lng in coords)  # OSRM sırası: boylam,enlem
    query = urllib.parse.urlencode(params)
    last_error = None
    for base in OSRM_URLS:
        try:
            data = _get_json(f"{base}/{service}/v1/driving/{points}?{query}")
            if data.get("code") != "Ok":
                raise ValueError(f"OSRM hatası: {data.get('code')} {data.get('message', '')}")
            return data
        except Exception as e:  # sunucu kapalı / zaman aşımı -> yedeğe geç
            last_error = e
    raise last_error


def geocode_locations(locations, use_cache=True):
    """Her lokasyonu Nominatim ile koordinata çevirir.

    Lokasyonda "osm_query" varsa adres yerine o aranır (OSM'de farklı
    isimle kayıtlı yerler için). Dönen liste google_maps.geocode_locations
    ile aynı biçimdedir.
    """
    cached = _load_cache("osm_geocode.json") if use_cache else None
    if cached and len(cached) == len(locations):
        return cached

    results = []
    for i, loc in enumerate(locations):
        if i > 0:
            time.sleep(1.1)  # Nominatim kullanım kuralı: saniyede en fazla 1 istek
        query = loc.get("osm_query", loc["address"])
        params = urllib.parse.urlencode({"q": query, "format": "jsonv2", "limit": 5,
                                         "countrycodes": "tr", "accept-language": "tr"})
        found = _get_json(f"{NOMINATIM_URL}?{params}")
        if not found:
            raise ValueError(f"Adres bulunamadı: {query}")
        # Mahalle aramalarında dükkân vb. yerine idari bölge/yerleşim sonucunu tercih et
        best = next((r for r in found if r.get("category") in ("boundary", "place")), found[0])
        results.append({
            "name": loc["name"],
            "address": loc["address"],
            "lat": float(best["lat"]),
            "lng": float(best["lon"]),
            "formatted_address": best.get("display_name", ""),
        })

    _save_cache("osm_geocode.json", results)
    return results


def build_distance_matrix(coords, use_cache=True):
    """OSRM Table servisiyle NxN mesafe (m) ve süre (sn) matrislerini oluşturur."""
    n = len(coords)
    cached = _load_cache("osm_distance_matrix.json") if use_cache else None
    if cached and len(cached["distance"]) == n:
        return np.array(cached["distance"], dtype=float), np.array(cached["duration"], dtype=float)

    data = _osrm("table", coords, {"annotations": "distance,duration"})
    distance = np.array(data["distances"], dtype=float)  # metre
    duration = np.array(data["durations"], dtype=float)  # saniye
    if np.isnan(distance).any() or np.isnan(duration).any():
        raise ValueError("Bazı noktalar arasında yol bulunamadı.")

    _save_cache("osm_distance_matrix.json",
                {"distance": distance.tolist(), "duration": duration.tolist()})
    return distance, duration


def get_route_geometry(coords, tour):
    """Turun tamamı için OSRM Route servisinden yol çizgisini alır.

    Dönen değer: [(lat, lng), ...] noktalardan oluşan tek bir liste.
    """
    cache_key = "osm_route_" + "-".join(map(str, tour)) + ".json"
    cached = _load_cache(cache_key)
    if cached:
        return [tuple(p) for p in cached]

    data = _osrm("route", [coords[i] for i in tour],
                 {"overview": "full", "geometries": "geojson"})
    path = [(lat, lng) for lng, lat in data["routes"][0]["geometry"]["coordinates"]]
    _save_cache(cache_key, path)
    return path
