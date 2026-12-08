"""Deterministic physical-engineering verification helpers for PLE agent tasks."""
from dataclasses import dataclass
import math


UNIT_TO_SI = {
    # Length -> m
    "m": ("L", 1.0),
    "mm": ("L", 1e-3),
    "cm": ("L", 1e-2),
    "in": ("L", 0.0254),
    "ft": ("L", 0.3048),
    # Force -> N
    "N": ("F", 1.0),
    "kN": ("F", 1e3),
    "lbf": ("F", 4.4482216152605),
    "kip": ("F", 4448.2216152605),
    # Pressure / Stress -> Pa
    "Pa": ("P", 1.0),
    "kPa": ("P", 1e3),
    "MPa": ("P", 1e6),
    "GPa": ("P", 1e9),
    "bar": ("P", 1e5),
    "psi": ("P", 6894.757293168),
    "ksi": ("P", 6894757.293168),
    # Mass -> kg
    "kg": ("M", 1.0),
    "g": ("M", 1e-3),
    "lbm": ("M", 0.45359237),
}


def to_si(value: float, unit: str) -> tuple[str, float]:
    """Convert a scalar engineering value to canonical SI base units."""
    if unit not in UNIT_TO_SI:
        raise ValueError(f"Unsupported unit: {unit}")
    dim, factor = UNIT_TO_SI[unit]
    return dim, float(value) * factor


def from_si(value_si: float, target_unit: str, expected_dim: str | None = None) -> float:
    """Convert a canonical SI value to target unit with optional dimension check."""
    if target_unit not in UNIT_TO_SI:
        raise ValueError(f"Unsupported target unit: {target_unit}")
    dim, factor = UNIT_TO_SI[target_unit]
    if expected_dim is not None and dim != expected_dim:
        raise ValueError(f"Dimension mismatch: expected {expected_dim}, got {dim} ({target_unit})")
    return float(value_si) / factor


@dataclass(frozen=True)
class CrossCheckResult:
    passed: bool
    rel_error: float
    tolerance: float
    message: str


def verify_dual_method(val_analytical: float, val_numerical: float, rel_tol: float = 0.01) -> CrossCheckResult:
    """Verify two independent engineering solution methods agree within rel_tol (default 1%)."""
    denom = max(abs(val_analytical), abs(val_numerical), 1e-12)
    rel_err = abs(val_analytical - val_numerical) / denom
    ok = rel_err <= rel_tol
    msg = (
        f"PASS: Dual-method agreement {rel_err*100:.3f}% <= {rel_tol*100:.2f}%"
        if ok
        else f"FAIL: Dual-method divergence {rel_err*100:.3f}% > {rel_tol*100:.2f}% — STOP and debug!"
    )
    return CrossCheckResult(passed=ok, rel_error=rel_err, tolerance=rel_tol, message=msg)


def check_safety_margin(applied_stress_pa: float, allowable_stress_pa: float, min_fos: float = 1.5) -> dict:
    """Deterministic Factor of Safety (FoS) and Margin of Safety (MoS) gate."""
    if applied_stress_pa <= 0:
        raise ValueError("applied_stress_pa must be > 0")
    fos = allowable_stress_pa / applied_stress_pa
    mos = (fos / min_fos) - 1.0
    return {
        "fos": round(fos, 4),
        "mos": round(mos, 4),
        "required_fos": min_fos,
        "compliant": fos >= min_fos,
    }
