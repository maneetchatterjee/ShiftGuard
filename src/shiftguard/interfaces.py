"""Hardware-independent typed contracts; concrete SafeVLA adapters are vendored."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Protocol, Any
import numpy as np

class Policy(Protocol):
    def predict(self, observation: dict[str, Any], instruction: str) -> np.ndarray: ...

class Robot(Protocol):
    """No implementation in this repository sends commands to physical hardware."""
    def observe(self) -> dict[str, Any]: ...
    def execute(self, command: np.ndarray) -> None: ...
    def emergency_stop(self) -> None: ...

@dataclass(frozen=True)
class Decision:
    action: np.ndarray
    mode: str
    reason: str
    threshold: float
    history_stratum: int
    certificate_valid: bool

