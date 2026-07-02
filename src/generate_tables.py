"""Generate all deterministic tables for the anonymous replication artifact."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable, List

import pandas as pd

from parameters import ROOT, load_parameters
from model import eta, effective_m, severity_weighted_value, welfare_margin

OUT = ROOT / "outputs"
TABLES = OUT / "tables"
TEX = OUT / "tables_tex"


def _round_df(df: pd.DataFrame, decimals: int = 3) -> pd.DataFrame:
    rounded = df.copy()
    for col in rounded.columns:
        if pd.api.types.is_numeric_dtype(rounded[col]):
            rounded[col] = rounded[col].round(decimals)
    return rounded


def _save(df: pd.DataFrame, name: str, tex_float_format: str = "%.1f") -> None:
    TABLES.mkdir(parents=True, exist_ok=True)
    TEX.mkdir(parents=True, exist_ok=True)
    df.to_csv(TABLES / f"{name}.csv", index=False)
    # TeX fragments are deliberately simple so authors can paste them into the manuscript if needed.
    with (TEX / f"{name}.tex").open("w", encoding="utf-8") as handle:
        handle.write(df.to_latex(index=False, escape=False, float_format=lambda x: tex_float_format % x))


def make_updated_synthetic(params: dict) -> pd.DataFrame:
    rows = []
    for m in [4, 8, 12, 16, 24, 32]:
        comp = welfare_margin(
            m,
            g=params["g_baseline"],
            rho_U=params["rho_U"],
            phi_L=params["phi_L"],
            h_bar=params["h_bar"],
            q_bar=params["q_bar"],
            n_agents=params["n_agents"],
            k_validation_cost=params["k_validation_cost"],
            f_false_positive_cost=params["f_false_positive_cost"],
            L_delay_loss=params["L_delay_loss"],
            K_V=params["K_V"],
            cost_per_variant=params["cost_per_variant"],
            delta_R_pay=params["delta_R_pay"],
        )
        rows.append(
            {
                "m": m,
                "eta_m": comp["eta_m"],
                "avoided_validation": comp["avoided_validation"],
                "avoided_false_positive": comp["avoided_false_positive"],
                "capacity_benefit": comp["capacity_benefit"],
                "generation_scoring_cost": comp["generation_scoring_cost"],
                "welfare_margin": comp["welfare_margin"],
            }
        )
    return _round_df(pd.DataFrame(rows), 3)


def make_q_sensitivity(params: dict) -> pd.DataFrame:
    rows = []
    for label, g in [
        ("g=0.40 baseline", params["g_baseline"]),
        ("g=0.35 lower-bound stress", params["g_lower_bound"]),
    ]:
        row = {"case": label}
        for q in [0.10, 0.20, 0.30, 0.40]:
            eta_override = eta(16, g) if "lower-bound" in label else None
            comp = welfare_margin(
                16,
                g=g,
                rho_U=params["rho_U"],
                phi_L=params["phi_L"],
                h_bar=params["h_bar"],
                q_bar=q,
                n_agents=params["n_agents"],
                k_validation_cost=params["k_validation_cost"],
                f_false_positive_cost=params["f_false_positive_cost"],
                L_delay_loss=params["L_delay_loss"],
                K_V=params["K_V"],
                cost_per_variant=params["cost_per_variant"],
                delta_R_pay=params["delta_R_pay"],
                eta_override=eta_override,
            )
            row[f"q_bar={q:.2f}"] = round(comp["welfare_margin"], 1)
        rows.append(row)
    return pd.DataFrame(rows)


def make_corr_sensitivity(params: dict) -> pd.DataFrame:
    rows = []
    for rho_bar in [0.00, 0.02, 0.05, 0.10]:
        m_eff_exact = effective_m(16, rho_bar) if rho_bar > 0 else 16.0
        comp = welfare_margin(
            16,
            g=params["g_baseline"],
            rho_U=params["rho_U"],
            phi_L=params["phi_L"],
            h_bar=params["h_bar"],
            q_bar=params["q_bar"],
            n_agents=params["n_agents"],
            k_validation_cost=params["k_validation_cost"],
            f_false_positive_cost=params["f_false_positive_cost"],
            L_delay_loss=params["L_delay_loss"],
            K_V=params["K_V"],
            cost_per_variant=params["cost_per_variant"],
            delta_R_pay=params["delta_R_pay"],
            rho_bar_corr=rho_bar,
            eta_override=eta(m_eff_exact, params["g_baseline"]),
        )
        rows.append(
            {
                "rho_bar": rho_bar,
                "m_eff": comp["m_eff"],
                "eta_m_after_correction": comp["eta_m"],
                "welfare_margin": comp["welfare_margin"],
            }
        )
    return _round_df(pd.DataFrame(rows), 3)


def make_shock_calib(params: dict) -> pd.DataFrame:
    regimes = [
        ("Pre-crisis baseline", 0.27, 0.20, 0.35, 0.20),
        ("Default AI-slop stress", 0.27, 0.35, 0.45, 0.20),
        ("Severe shock (stress rho_U)", 0.40, 0.50, 0.55, 0.20),
        ("Conservative reallocation", 0.27, 0.35, 0.45, 0.10),
    ]
    rows = []
    for name, rho_U, phi_L, h_bar, q_bar in regimes:
        comp = welfare_margin(
            16,
            g=params["g_baseline"],
            rho_U=rho_U,
            phi_L=phi_L,
            h_bar=h_bar,
            q_bar=q_bar,
            n_agents=params["n_agents"],
            k_validation_cost=params["k_validation_cost"],
            f_false_positive_cost=params["f_false_positive_cost"],
            L_delay_loss=params["L_delay_loss"],
            K_V=params["K_V"],
            cost_per_variant=params["cost_per_variant"],
            delta_R_pay=params["delta_R_pay"],
        )
        rows.append(
            {
                "regime": name,
                "rho_U": rho_U,
                "phi_L": phi_L,
                "h_bar": h_bar,
                "q_bar": q_bar,
                "welfare_margin": comp["welfare_margin"],
            }
        )
    return _round_df(pd.DataFrame(rows), 3)


def make_coalition_grid(params: dict) -> pd.DataFrame:
    eta12 = round(eta(12, params["g_baseline"]), 3)
    rows = []
    for m in [8, 12, 16, 24]:
        eta_m = round(eta(m, params["g_baseline"]), 3)
        penalty_product = 0.0 if eta12 == 0 else params["coalition_base_penalty_product_m12_c3"] * eta_m / eta12
        surplus = params["coalition_base_surplus_c3"]
        rows.append(
            {
                "m": m,
                "eta_col": eta_m,
                "pC_times_PC": penalty_product,
                "Omega_C": surplus,
                "coalition_margin": penalty_product - surplus,
            }
        )
    return _round_df(pd.DataFrame(rows), 3)


def make_coalition_size_grid(params: dict) -> pd.DataFrame:
    rows = []
    for c in [2, 3, 4, 5]:
        penalty_product = 2.56 * (1.0 + 0.08 * (c - 3))
        surplus = 1.00 * (1.0 + 0.25 * (c - 3))
        rows.append(
            {
                "coalition_size": c,
                "pC_times_PC": penalty_product,
                "Omega_C": surplus,
                "coalition_margin": penalty_product - surplus,
            }
        )
    return _round_df(pd.DataFrame(rows), 3)


def make_shock_margin(params: dict) -> pd.DataFrame:
    rows = []
    for m in [12, 16]:
        row = {"m": m}
        for n in [100, 150]:
            comp = welfare_margin(
                m,
                g=params["g_baseline"],
                rho_U=params["rho_U"],
                phi_L=params["phi_L"],
                h_bar=params["h_bar"],
                q_bar=params["q_bar"],
                n_agents=n,
                k_validation_cost=params["k_validation_cost"],
                f_false_positive_cost=params["f_false_positive_cost"],
                L_delay_loss=params["L_delay_loss"],
                K_V=params["K_V"],
                cost_per_variant=params["cost_per_variant"],
                delta_R_pay=params["delta_R_pay"],
            )
            row[f"n={n}_margin"] = comp["welfare_margin"]
        rows.append(row)
    return _round_df(pd.DataFrame(rows), 3)


def make_tail_risk(params: dict) -> pd.DataFrame:
    dist = params["severity_distribution"]
    schedules = [
        ("Capped baseline", 10.0),
        ("High-tail sensitivity", 20.0),
        ("Power-tail stress", 50.0),
    ]
    base_values = dict(params["severity_values_baseline"])
    base_bar = severity_weighted_value(dist, base_values)
    rows = []
    for label, critical_value in schedules:
        values = dict(base_values)
        values["Critical"] = critical_value
        bar_B = severity_weighted_value(dist, values)
        reserve_factor = bar_B / base_bar
        rows.append(
            {
                "severity_schedule": label,
                "B_Critical": critical_value,
                "bar_B": bar_B,
                "reserve_factor": reserve_factor,
                "reward_cap_term_if_baseline_100": reserve_factor * 100.0,
            }
        )
    return _round_df(pd.DataFrame(rows), 3)


def generate_all() -> None:
    params = load_parameters()
    OUT.mkdir(parents=True, exist_ok=True)
    TABLES.mkdir(parents=True, exist_ok=True)
    TEX.mkdir(parents=True, exist_ok=True)

    table_map = {
        "updated_synthetic": make_updated_synthetic(params),
        "q_sensitivity": make_q_sensitivity(params),
        "corr_sensitivity": make_corr_sensitivity(params),
        "shock_calib": make_shock_calib(params),
        "coalition_grid": make_coalition_grid(params),
        "coalition_size_grid": make_coalition_size_grid(params),
        "shock_margin": make_shock_margin(params),
        "tail_risk": make_tail_risk(params),
    }
    for name, df in table_map.items():
        _save(df, name)

    manifest = {
        "tables": sorted(table_map.keys()),
        "parameters_file": "configs/default_parameters.json",
        "note": "Generated by deterministic replication scripts with no private data or network access.",
    }
    with (OUT / "manifest.json").open("w", encoding="utf-8") as handle:
        json.dump(manifest, handle, indent=2)


if __name__ == "__main__":
    generate_all()
