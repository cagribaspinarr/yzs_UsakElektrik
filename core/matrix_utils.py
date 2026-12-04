"""Mesafe matrisi yardımcı fonksiyonları."""

import numpy as np
import pandas as pd

from core.haversine import haversine

# Şehir içi yollar düz değildir; kuş uçuşu mesafeyi yaklaşık yol mesafesine
# çevirmek için kullanılan katsayı ve ortalama şehir içi hız (yalnızca yedek mod).
ROAD_FACTOR = 1.3
AVG_SPEED_KMH = 30.0


def haversine_matrix(coords):
    """Koordinat listesinden kuş uçuşu mesafe matrisi (metre) oluşturur."""
    n = len(coords)
    matrix = np.zeros((n, n))
    for i in range(n):
        for j in range(n):
            if i != j:
                matrix[i, j] = haversine(coords[i], coords[j]) * 1000
    return matrix


def estimated_matrices(coords):
    """API anahtarı yokken kullanılan tahmini mesafe (m) ve süre (sn) matrisleri."""
    distance = haversine_matrix(coords) * ROAD_FACTOR
    duration = distance / 1000 / AVG_SPEED_KMH * 3600
    return distance, duration


def tour_cost(tour, matrix):
    """Verilen turun toplam maliyetini hesaplar (tur başa dönüşü içermelidir)."""
    return float(sum(matrix[a, b] for a, b in zip(tour[:-1], tour[1:])))


def to_dataframe(matrix, names, scale=1.0, decimals=1):
    """Matrisi okunabilir bir tabloya çevirir (ör. metre -> km için scale=1/1000)."""
    return pd.DataFrame(np.round(matrix * scale, decimals), index=names, columns=names)
