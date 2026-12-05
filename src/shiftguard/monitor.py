"""Reference-standardized discrepancy, not a density ratio or causal test."""
from __future__ import annotations
import numpy as np

class ShiftMonitor:
    def fit(self, x: np.ndarray) -> "ShiftMonitor":
        x = np.asarray(x, float)
        if x.ndim != 2 or len(x) < 2 or not np.isfinite(x).all():
            raise ValueError("finite reference matrix with at least two rows required")
        self.mean = x.mean(0)
        self.scale = np.maximum(x.std(0), 1e-3)
        self.cutoff = float(np.quantile(self.score(x), .99))
        return self
    def score(self, x: np.ndarray) -> np.ndarray:
        return np.sqrt(np.mean(((np.asarray(x)-self.mean)/self.scale)**2, axis=-1))
    def flagged(self, x: np.ndarray) -> np.ndarray:
        return self.score(x) > self.cutoff

