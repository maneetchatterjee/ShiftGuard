"""Checked convex geometric projection. Failure is explicit and uncertified."""
from __future__ import annotations
from dataclasses import dataclass
import numpy as np
from scipy.optimize import minimize, Bounds, LinearConstraint

@dataclass(frozen=True)
class FilterResult:
    action: np.ndarray
    feasible: bool
    residual: float
    status: str

def project_action(nominal, A, b, low, high, tolerance=1e-6) -> FilterResult:
    nominal, A, b, low, high = map(lambda x: np.asarray(x, float), (nominal, A, b, low, high))
    n = len(nominal)
    if A.shape != (len(b), n) or low.shape != (n,) or high.shape != (n,):
        raise ValueError("incompatible QP dimensions")
    if any(not np.isfinite(x).all() for x in (nominal,A,b,low,high)) or np.any(low > high):
        raise ValueError("nonfinite inputs or inverted bounds")
    initial = np.clip(nominal, low, high)
    constraints = [LinearConstraint(A, b, np.inf)] if len(b) else []
    result = minimize(lambda x: .5 * np.sum((x-nominal)**2), initial,
                      jac=lambda x: x-nominal, bounds=Bounds(low,high),
                      constraints=constraints, method="SLSQP", options={"maxiter":100,"ftol":1e-10})
    x = result.x
    residual = float(max(np.max(b - A @ x, initial=0), np.max(low-x),np.max(x-high)))
    feasible = bool(result.success and np.isfinite(x).all() and residual <= tolerance)
    # A zero command is a containment request, never a claim that braking is safe.
    return FilterResult(x if feasible else np.zeros(n), feasible, residual, str(result.message))

