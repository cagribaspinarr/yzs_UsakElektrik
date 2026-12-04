"""
Senaryo 2 lokasyonları: Uşak Merkez'de arıza bildirilen 15 mahalle
ve teknik ekibin çıkış noktası (elektrik dağıtım işletme binası).

Gerçek koordinatlar adreslerden OpenStreetMap Nominatim (core/osm.py) veya
Google Maps Geocoding API (core/google_maps.py) ile alınır. "osm_query",
OpenStreetMap'te farklı isimle kayıtlı yerler için kullanılan arama metnidir. Aşağıdaki "yaklaşık" koordinatlar yalnızca API
anahtarı olmadan uygulamayı denemek için kullanılan yedek değerlerdir.
"""

# Ekibin çıkış ve dönüş noktası
DEPOT = {
    "name": "OEDAŞ Uşak (Çıkış)",
    "address": "OEDAŞ Uşak İl Müdürlüğü, Uşak, Türkiye",
    "approx": (38.6800, 29.4060),
    "osm_query": "Osmangazi Elektrik Uşak",  # OpenStreetMap'teki kayıtlı adı
}

# Arıza bildirilen 15 mahalle
NEIGHBORHOODS = [
    {"name": "Kemalöz",           "address": "Kemalöz Mahallesi, Merkez, Uşak, Türkiye",           "approx": (38.6905, 29.3925)},
    {"name": "Fevzi Çakmak",      "address": "Fevzi Çakmak Mahallesi, Merkez, Uşak, Türkiye",      "approx": (38.6700, 29.4210)},
    {"name": "Elmalıdere",        "address": "Elmalıdere Mahallesi, Merkez, Uşak, Türkiye",        "approx": (38.6640, 29.3920)},
    {"name": "Atatürk",           "address": "Atatürk Mahallesi, Merkez, Uşak, Türkiye",           "approx": (38.6760, 29.4030)},
    {"name": "Cumhuriyet",        "address": "Cumhuriyet Mahallesi, Merkez, Uşak, Türkiye",        "approx": (38.6720, 29.4110)},
    {"name": "İslice",            "address": "İslice Mahallesi, Merkez, Uşak, Türkiye",            "approx": (38.6850, 29.4180)},
    {"name": "Dikilitaş",         "address": "Dikilitaş Mahallesi, Merkez, Uşak, Türkiye",         "approx": (38.6880, 29.4060)},
    {"name": "Ünalan",            "address": "Ünalan Mahallesi, Merkez, Uşak, Türkiye",            "approx": (38.6600, 29.4050)},
    {"name": "Durak",             "address": "Durak Mahallesi, Merkez, Uşak, Türkiye",             "approx": (38.6810, 29.3990)},
    {"name": "Kurtuluş",          "address": "Kurtuluş Mahallesi, Merkez, Uşak, Türkiye",          "approx": (38.6770, 29.4150)},
    {"name": "Bölme",             "address": "Bölme Mahallesi, Merkez, Uşak, Türkiye",             "approx": (38.6950, 29.4120),
     "osm_query": "Bölme, Uşak Merkez, Uşak"},
    {"name": "Karaağaç",          "address": "Karaağaç Mahallesi, Merkez, Uşak, Türkiye",          "approx": (38.6690, 29.3980)},
    {"name": "Köme",              "address": "Köme Mahallesi, Merkez, Uşak, Türkiye",              "approx": (38.6560, 29.4180)},
    {"name": "Aybey",             "address": "Aybey Mahallesi, Merkez, Uşak, Türkiye",             "approx": (38.6990, 29.3990)},
    {"name": "Mehmet Akif Ersoy", "address": "Mehmet Akif Ersoy Mahallesi, Merkez, Uşak, Türkiye", "approx": (38.6620, 29.4300)},
]


def get_locations():
    """Depo ilk sırada olacak şekilde tüm lokasyonları döndürür (index 0 = depo)."""
    return [DEPOT] + NEIGHBORHOODS
