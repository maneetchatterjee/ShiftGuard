"""Episode-block, label-conditional calibration; fixed history strata.

The event controlled under exchangeability is missing ANY counterfactually unsafe
proposal in a NEW unsafe episode, within a fixed stratum. It is NOT P(unsafe|execute).
Adaptive updates require fully observed block labels, including rejected proposals.
"""
from __future__ import annotations
from dataclasses import dataclass, field
import math
from typing import Iterable
import numpy as np


def upper_quantile(scores: Iterable[float], alpha: float) -> float:
    """Exact split-conformal upper order statistic with an infinity atom."""
    x = np.asarray(list(scores), dtype=float)
    if x.ndim != 1 or not np.isfinite(x).all():
        raise ValueError("scores must be a finite vector")
    if alpha <= 0:
        return math.inf
    if alpha >= 1:
        return -math.inf
    k = math.ceil((len(x) + 1) * (1 - alpha))
    return math.inf if k > len(x) else float(np.sort(x)[k - 1])


@dataclass
class InterventionHistory:
    """Pre-action history only. Current action never affects its own stratum."""
    decay: float = 0.9
    level: float = 0.0
    last_magnitude: float = 0.0
    def stratum(self) -> int:
        return int(self.level > 0.05)
    def update(self, nominal: np.ndarray, executed: np.ndarray) -> None:
        nominal, executed = np.asarray(nominal), np.asarray(executed)
        self.last_magnitude = float(np.linalg.norm(nominal - executed))
        changed = float(self.last_magnitude > 1e-3)
        self.level = self.decay * self.level + (1 - self.decay) * changed


def unsafe_block_scores(p: np.ndarray, y: np.ndarray, strata: np.ndarray) -> dict[int, float]:
    p, y, strata = np.asarray(p, float), np.asarray(y), np.asarray(strata)
    if not (p.shape == y.shape == strata.shape) or p.ndim != 1:
        raise ValueError("p, y, strata must be equal length vectors")
    if not np.isfinite(p).all() or np.any((p < 0) | (p > 1)) or not np.isin(y, [0, 1]).all():
        raise ValueError("invalid probability or label")
    return {int(g): float(np.max(1 - p[(y == 1) & (strata == g)]))
            for g in np.unique(strata) if np.any((y == 1) & (strata == g))}


@dataclass
class BlockCalibrator:
    alpha: float = 0.1
    conditional: bool = False
    adaptive: bool = False
    gamma: float = 0.02
    min_blocks: int = 10
    scores: dict[int, list[float]] = field(default_factory=dict)
    levels: dict[int, float] = field(default_factory=dict)
    updates: list[dict] = field(default_factory=list)
    _fitted: bool = False

    def __post_init__(self) -> None:
        if not 0 < self.alpha < 1 or self.gamma <= 0 or self.min_blocks < 1:
            raise ValueError("invalid calibration parameters")

    def fit(self, episodes: Iterable[dict]) -> "BlockCalibrator":
        if self._fitted:
            raise RuntimeError("create a new calibrator to refit")
        seen = set()
        for ep in episodes:
            key = ep["episode_id"]
            if key in seen:
                raise ValueError(f"duplicate episode {key}")
            seen.add(key)
            y = np.asarray(ep["y"])
            s = np.asarray(ep["strata"]) if self.conditional else np.zeros_like(y)
            for g, v in unsafe_block_scores(ep["p"], y, s).items():
                self.scores.setdefault(g, []).append(v)
        self.levels = {g: self.alpha for g in self.scores}
        self._fitted = True
        return self

    def quantile(self, stratum: int) -> float:
        if not self._fitted:
            raise RuntimeError("calibrator has not been fitted")
        g = int(stratum) if self.conditional else 0
        x = self.scores.get(g, [])
        if len(x) < self.min_blocks:
            return math.inf  # no unsupported sparse-group guarantee
        return upper_quantile(x, self.levels.get(g, self.alpha))

    def threshold(self, stratum: int) -> float:
        q = self.quantile(stratum)
        return float(np.clip(1 - q, 0, 1)) if math.isfinite(q) else (0.0 if q > 0 else float(np.nextafter(1.,math.inf)))

    def reject(self, probability: float, stratum: int) -> bool:
        if not math.isfinite(probability) or not 0 <= probability <= 1:
            return True
        return probability >= self.threshold(stratum)

    def observe_completed_episode(self, ep: dict, predicted_quantiles: dict[int, float]) -> None:
        """Update AFTER the whole episode. No label is used in its own prediction.

        Frozen score bank and unprojected ACI recursion. Missing labels must not be
        replaced by realized outcomes of corrected actions. Bank not updated here.
        """
        if not self.adaptive:
            return
        y = np.asarray(ep["y"])
        strata = np.asarray(ep["strata"]) if self.conditional else np.zeros_like(y)
        for g, value in unsafe_block_scores(ep["p"], y, strata).items():
            if g not in predicted_quantiles:
                raise ValueError("pre-episode quantile required for every visited group")
            miss = int(value > predicted_quantiles[g])
            old = self.levels.get(g, self.alpha)
            self.levels[g] = old + self.gamma * (self.alpha - miss)
            self.updates.append(dict(episode_id=ep["episode_id"], stratum=g, miss=miss,
                                     alpha_before=old, alpha_after=self.levels[g]))

