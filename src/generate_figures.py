"""Generate manuscript sensitivity figures from deterministic table formulas."""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
matplotlib.rcParams["pdf.fonttype"] = 42
matplotlib.rcParams["ps.fonttype"] = 42
import matplotlib.pyplot as plt
import numpy as np

from parameters import ROOT, load_parameters
from model import welfare_margin

FIG = ROOT / "outputs" / "figures"


def coalition_size_plot() -> None:
    sizes = np.array([1, 2, 3, 5, 10, 15, 20])
    rates_pct = 100 * np.array([0.01, 0.02, 0.035, 0.048, 0.11, 0.17, 0.24])
    plt.figure(figsize=(4.4, 2.8))
    plt.plot(sizes, rates_pct, marker="o")
    plt.xlabel("Coalition size |C|")
    plt.ylabel("Collusion success rate (%)")
    plt.ylim(0, 30)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(FIG / "coalition_size_plot.pdf")
    plt.close()


def synthetic_phase_plot(params: dict) -> None:
    m_vals = np.array([4, 8, 12, 16, 24, 32])
    gains = []
    for m in m_vals:
        gains.append(
            welfare_margin(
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
            )["welfare_margin"]
        )
    plt.figure(figsize=(4.4, 2.8))
    plt.axhline(0, linestyle="--", linewidth=1)
    plt.plot(m_vals, np.array(gains), marker="o")
    plt.xlabel("Number of variants m")
    plt.ylabel("Welfare gain (points)")
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(FIG / "synthetic_phase_plot_updated.pdf")
    plt.close()


def welfare_heatmap(params: dict) -> None:
    phi_vals = np.linspace(0.15, 0.55, 9)
    q_vals = np.linspace(0.05, 0.40, 8)
    z = np.zeros((len(q_vals), len(phi_vals)))
    for i, q in enumerate(q_vals):
        for j, phi in enumerate(phi_vals):
            z[i, j] = welfare_margin(
                16,
                g=params["g_baseline"],
                rho_U=params["rho_U"],
                phi_L=float(phi),
                h_bar=params["h_bar"],
                q_bar=float(q),
                n_agents=params["n_agents"],
                k_validation_cost=params["k_validation_cost"],
                f_false_positive_cost=params["f_false_positive_cost"],
                L_delay_loss=params["L_delay_loss"],
                K_V=params["K_V"],
                cost_per_variant=params["cost_per_variant"],
                delta_R_pay=params["delta_R_pay"],
            )["welfare_margin"]
    plt.figure(figsize=(4.4, 2.8))
    im = plt.imshow(
        z,
        origin="lower",
        aspect="auto",
        extent=[phi_vals.min(), phi_vals.max(), q_vals.min(), q_vals.max()],
    )
    plt.xlabel("Low-effort mass phi_L")
    plt.ylabel("Freed-capacity reach q_bar")
    cbar = plt.colorbar(im)
    cbar.set_label("Welfare margin")
    plt.tight_layout()
    plt.savefig(FIG / "welfare_heatmap.pdf")
    plt.close()


def generate_all() -> None:
    FIG.mkdir(parents=True, exist_ok=True)
    params = load_parameters()
    coalition_size_plot()
    synthetic_phase_plot(params)
    welfare_heatmap(params)


if __name__ == "__main__":
    generate_all()
