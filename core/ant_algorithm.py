"""
Karınca Kolonisi Optimizasyonu (Ant Colony Optimization - ACO)

Gezgin satıcı problemi (TSP) için klasik Ant System yaklaşımı:
  1. Her karınca depodan başlar ve tüm noktaları birer kez ziyaret eder.
  2. i noktasından j noktasına geçme olasılığı:
         P(i,j) = [tau(i,j)^alpha * eta(i,j)^beta] / toplam(ziyaret edilmemişler)
     tau = feromon miktarı, eta = 1 / mesafe (sezgisel bilgi)
  3. Tüm karıncalar turunu bitirince feromon buharlaşır:
         tau = (1 - rho) * tau
  4. Her karınca geçtiği kenarlara Q / tur_uzunluğu kadar feromon bırakır.
  5. Ek olarak en iyi tura (elitist) ekstra feromon eklenir.
"""

import numpy as np


class AntColony:
    def __init__(self, dist_matrix, n_ants=30, n_iterations=150, alpha=1.0, beta=3.0,
                 evaporation=0.4, q=100.0, start=0, seed=None):
        self.dist = np.array(dist_matrix, dtype=float)
        self.n = len(self.dist)
        self.n_ants = n_ants
        self.n_iterations = n_iterations
        self.alpha = alpha
        self.beta = beta
        self.rho = evaporation
        self.q = q
        self.start = start
        self.rng = np.random.default_rng(seed)

        # Sezgisel bilgi: yakın noktalar daha cazip. Köşegende 0'a bölmeyi önle.
        safe_dist = self.dist.copy()
        np.fill_diagonal(safe_dist, np.inf)
        safe_dist[safe_dist == 0] = 1e-6
        self.eta = 1.0 / safe_dist

        # Başlangıç feromonu: tüm kenarlarda eşit
        self.pheromone = np.ones((self.n, self.n))

        self.best_tour = None
        self.best_cost = np.inf
        self.history = []        # her iterasyondaki en iyi (global) maliyet
        self.iter_best = []      # her iterasyonun kendi en iyi maliyeti

    def _tour_cost(self, tour):
        return sum(self.dist[a, b] for a, b in zip(tour[:-1], tour[1:]))

    def _build_tour(self):
        """Bir karıncanın olasılıksal olarak tur oluşturması."""
        tour = [self.start]
        visited = np.zeros(self.n, dtype=bool)
        visited[self.start] = True

        for _ in range(self.n - 1):
            current = tour[-1]
            weights = (self.pheromone[current] ** self.alpha) * (self.eta[current] ** self.beta)
            weights[visited] = 0.0

            total = weights.sum()
            if total == 0:  # sayısal sorun olursa kalanlardan rastgele seç
                candidates = np.flatnonzero(~visited)
                nxt = self.rng.choice(candidates)
            else:
                nxt = self.rng.choice(self.n, p=weights / total)

            tour.append(int(nxt))
            visited[nxt] = True

        tour.append(self.start)  # depoya geri dön
        return tour

    def _update_pheromone(self, tours, costs):
        # 1) Buharlaşma
        self.pheromone *= (1 - self.rho)

        # 2) Her karıncanın feromon bırakması
        for tour, cost in zip(tours, costs):
            deposit = self.q / cost
            for a, b in zip(tour[:-1], tour[1:]):
                self.pheromone[a, b] += deposit
                self.pheromone[b, a] += deposit  # simetrik kabul

        # 3) Elitist güncelleme: global en iyi tur ek feromon alır
        deposit = self.q / self.best_cost
        for a, b in zip(self.best_tour[:-1], self.best_tour[1:]):
            self.pheromone[a, b] += deposit
            self.pheromone[b, a] += deposit

        # Feromonun aşırı küçülmesini önle
        np.clip(self.pheromone, 1e-6, None, out=self.pheromone)

    def run(self, callback=None):
        """Algoritmayı çalıştırır. callback(iterasyon, en_iyi_maliyet) ilerleme için."""
        for it in range(self.n_iterations):
            tours = [self._build_tour() for _ in range(self.n_ants)]
            costs = [self._tour_cost(t) for t in tours]

            best_idx = int(np.argmin(costs))
            if costs[best_idx] < self.best_cost:
                self.best_cost = costs[best_idx]
                self.best_tour = tours[best_idx]

            self._update_pheromone(tours, costs)
            self.history.append(self.best_cost)
            self.iter_best.append(costs[best_idx])

            if callback:
                callback(it + 1, self.best_cost)

        return self.best_tour, self.best_cost
