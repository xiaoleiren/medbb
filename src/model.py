"""Deterministic formulas used by the manuscript's calibration tables."""
from __future__ import annotations

from math import exp
from typing import Dict


def eta(m: float, g: float, range_q: float = 1.0) -> float:
    """Hoeffding-based lower-bound detection/separation power."""
    return max(0.0, 1.0 - 2.0 * exp(-float(m) * g * g / (2.0 * range_q * range_q)))


def effective_m(m: float, rho_bar: float) -> float:
    """Equicorrelation effective sample size m/[1+(m-1)rho]."""
    return float(m) / (1.0 + (float(m) - 1.0) * float(rho_bar))


def welfare_margin(
    m: float,
    *,
    g: float,
    rho_U: float,
    phi_L: float,
    h_bar: float,
    q_bar: float,
    n_agents: float,
    k_validation_cost: float,
    f_false_positive_cost: float,
    L_delay_loss: float,
    K_V: float,
    cost_per_variant: float,
    delta_R_pay: float = 0.0,
    rho_bar_corr: float = 0.0,
    eta_override: float | None = None,
) -> Dict[str, float]:
    """Return all components of Proposition welfare under the calibrated stress-test model."""
    m_eff = effective_m(m, rho_bar_corr) if rho_bar_corr > 0 else float(m)
    # The manuscript reports eta_m to three decimals in the baseline m-grid tables.
    # Some lower-bound stress rows use the exact formula because eta_m is not displayed.
    eta_m = float(eta_override) if eta_override is not None else round(eta(m_eff, g), 3)
    avoided_validation = k_validation_cost * eta_m * rho_U * n_agents
    avoided_false_positive = f_false_positive_cost * eta_m * phi_L * h_bar * n_agents
    freed_capacity = min((eta_m * rho_U + eta_m * phi_L * h_bar) * n_agents, K_V)
    capacity_benefit = L_delay_loss * q_bar * freed_capacity
    generation_scoring_cost = cost_per_variant * m
    margin = (
        avoided_validation
        + avoided_false_positive
        + capacity_benefit
        - generation_scoring_cost
        - delta_R_pay
    )
    return {
        "m": float(m),
        "m_eff": m_eff,
        "eta_m": eta_m,
        "avoided_validation": avoided_validation,
        "avoided_false_positive": avoided_false_positive,
        "freed_capacity": freed_capacity,
        "capacity_benefit": capacity_benefit,
        "generation_scoring_cost": generation_scoring_cost,
        "delta_R_pay": delta_R_pay,
        "welfare_margin": margin,
    }


def severity_weighted_value(distribution: Dict[str, float], values: Dict[str, float]) -> float:
    return sum(distribution[name] * values[name] for name in distribution)
