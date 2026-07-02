"""Deterministic consistency checks for manuscript tables."""
from __future__ import annotations

import math
import subprocess
import sys
from pathlib import Path

import pandas as pd

from parameters import ROOT

EXPECTED = {
    "q_sensitivity": {
        ("g=0.40 baseline", "q_bar=0.10"): 34.2,
        ("g=0.40 baseline", "q_bar=0.20"): 43.7,
        ("g=0.40 baseline", "q_bar=0.30"): 53.2,
        ("g=0.40 baseline", "q_bar=0.40"): 62.7,
        ("g=0.35 lower-bound stress", "q_bar=0.10"): 18.6,
        ("g=0.35 lower-bound stress", "q_bar=0.20"): 24.0,
        ("g=0.35 lower-bound stress", "q_bar=0.30"): 29.3,
        ("g=0.35 lower-bound stress", "q_bar=0.40"): 34.6,
    },
    "shock_calib": {
        "Pre-crisis baseline": 32.0,
        "Default AI-slop stress": 43.7,
        "Severe shock (stress rho_U)": 70.9,
        "Conservative reallocation": 34.2,
    },
    "coalition_grid": {
        8: -1.00,
        12: 0.35,
        16: 1.56,
        24: 3.08,
    },
    "coalition_size_grid": {
        2: 1.61,
        3: 1.56,
        4: 1.52,
        5: 1.47,
    },
    "shock_margin": {
        (12, "n=100_margin"): 22.7,
        (12, "n=150_margin"): 34.6,
        (16, "n=100_margin"): 43.7,
        (16, "n=150_margin"): 66.2,
    },
    "corr_sensitivity": {
        0.00: 43.7,
        0.02: 24.3,
        0.05: 2.5,
        0.10: -1.3,
    },
    "tail_risk": {
        "Capped baseline": 100,
        "High-tail sensitivity": 117,
        "Power-tail stress": 167,
    },
}


def close_enough(actual: float, expected: float, tol: float = 0.06) -> bool:
    return math.isclose(round(actual, 1), expected, abs_tol=tol)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def run_generation() -> None:
    subprocess.run([sys.executable, str(ROOT / "src" / "generate_tables.py")], check=True)
    subprocess.run([sys.executable, str(ROOT / "src" / "generate_figures.py")], check=True)


def check_q_sensitivity() -> None:
    df = pd.read_csv(ROOT / "outputs" / "tables" / "q_sensitivity.csv")
    for (case, column), expected in EXPECTED["q_sensitivity"].items():
        actual = float(df.loc[df["case"] == case, column].iloc[0])
        require(close_enough(actual, expected), f"q_sensitivity {case} {column}: {actual} != {expected}")
    print("PASS q_sensitivity")


def check_shock_calib() -> None:
    df = pd.read_csv(ROOT / "outputs" / "tables" / "shock_calib.csv")
    for regime, expected in EXPECTED["shock_calib"].items():
        actual = float(df.loc[df["regime"] == regime, "welfare_margin"].iloc[0])
        require(close_enough(actual, expected), f"shock_calib {regime}: {actual} != {expected}")
    print("PASS shock_calib")


def check_coalition_grid() -> None:
    df = pd.read_csv(ROOT / "outputs" / "tables" / "coalition_grid.csv")
    for m, expected in EXPECTED["coalition_grid"].items():
        actual = float(df.loc[df["m"] == m, "coalition_margin"].iloc[0])
        require(close_enough(actual, expected), f"coalition_grid m={m}: {actual} != {expected}")
    print("PASS coalition_grid")


def check_coalition_size_grid() -> None:
    df = pd.read_csv(ROOT / "outputs" / "tables" / "coalition_size_grid.csv")
    for c, expected in EXPECTED["coalition_size_grid"].items():
        actual = float(df.loc[df["coalition_size"] == c, "coalition_margin"].iloc[0])
        require(close_enough(actual, expected), f"coalition_size_grid c={c}: {actual} != {expected}")
    print("PASS coalition_size_grid")


def check_shock_margin() -> None:
    df = pd.read_csv(ROOT / "outputs" / "tables" / "shock_margin.csv")
    for (m, column), expected in EXPECTED["shock_margin"].items():
        actual = float(df.loc[df["m"] == m, column].iloc[0])
        require(close_enough(actual, expected), f"shock_margin m={m} {column}: {actual} != {expected}")
    print("PASS shock_margin")


def check_corr_sensitivity() -> None:
    df = pd.read_csv(ROOT / "outputs" / "tables" / "corr_sensitivity.csv")
    for rho, expected in EXPECTED["corr_sensitivity"].items():
        actual = float(df.loc[df["rho_bar"] == rho, "welfare_margin"].iloc[0])
        require(close_enough(actual, expected), f"corr_sensitivity rho={rho}: {actual} != {expected}")
    print("PASS corr_sensitivity")


def check_tail_risk() -> None:
    df = pd.read_csv(ROOT / "outputs" / "tables" / "tail_risk.csv")
    for label, expected in EXPECTED["tail_risk"].items():
        actual = float(df.loc[df["severity_schedule"] == label, "reward_cap_term_if_baseline_100"].iloc[0])
        require(close_enough(actual, expected, tol=0.6), f"tail_risk {label}: {actual} != {expected}")
    print("PASS tail_risk")


def check_figures() -> None:
    fig_dir = ROOT / "outputs" / "figures"
    for name in ["coalition_size_plot.pdf", "synthetic_phase_plot_updated.pdf", "welfare_heatmap.pdf"]:
        path = fig_dir / name
        require(path.exists() and path.stat().st_size > 1000, f"missing or empty figure: {name}")
    print("PASS figures")


def main() -> None:
    run_generation()
    check_q_sensitivity()
    check_shock_calib()
    check_coalition_grid()
    check_coalition_size_grid()
    check_shock_margin()
    check_corr_sensitivity()
    check_tail_risk()
    check_figures()
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
