"""Kuş uçuşu (haversine) mesafe hesabı.

Derste kullanılan yöntem. Projede API anahtarı olmadığında yedek
olarak ve Google sonuçlarıyla karşılaştırma için kullanılır.
"""

import math

EARTH_RADIUS_KM = 6371.0


def haversine(coord1, coord2):
    """İki (enlem, boylam) noktası arasındaki kuş uçuşu mesafeyi km olarak döndürür."""
    lat1, lon1 = map(math.radians, coord1)
    lat2, lon2 = map(math.radians, coord2)

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    c = 2 * math.asin(math.sqrt(a))
    return EARTH_RADIUS_KM * c
