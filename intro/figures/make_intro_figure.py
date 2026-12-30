#!/usr/bin/env python3
"""Generate companion introduction figure for the magnetized Spitzer isothermal slab."""
from pathlib import Path
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "code"))
from verify_spitzer_spectral import spitzer_jacobi_eigs, params, R_root

OUT_DIR = Path(__file__).resolve().parent

plt.rcParams.update({
    "font.family": "serif",
    "font.size": 9.5,
    "axes.labelsize": 10,
    "axes.titlesize": 10.2,
    "legend.fontsize": 8.0,
    "xtick.labelsize": 8.5,
    "ytick.labelsize": 8.5,
    "axes.linewidth": 0.8,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
})


def main():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.2, 3.9))

    # Panel (a): Dispersion curves showing magnetic suppression while k_J = 1 stays fixed
    k_grid = np.linspace(0.02, 0.995, 45)
    P_curve = k_grid * (1.0 - k_grid) * (k_grid + 2.0) / (k_grid + 1.0)
    r_zero = np.array([spitzer_jacobi_eigs(float(kv), 0.0, M=35)[0] for kv in k_grid])
    r_one = np.array([spitzer_jacobi_eigs(float(kv), 1.0, M=35)[0] for kv in k_grid])
    r_ten = np.array([spitzer_jacobi_eigs(float(kv), 10.0, M=35)[0] for kv in k_grid])

    ax1.fill_between(k_grid, P_curve, r_zero, color="#0d9488", alpha=0.14, label="Magnetic slowdown band")
    ax1.plot(k_grid, r_zero, "-", color="#dc2626", lw=1.7, label=r"Unmagnetized ($B_0 = 0$)")
    ax1.plot(k_grid, r_one, "-", color="#0f766e", lw=1.6, label=r"Moderate field ($B_0^2 = 1$)")
    ax1.plot(k_grid, r_ten, "-", color="#1d4ed8", lw=1.5, label=r"Strong field ($B_0^2 = 10$)")
    ax1.plot(k_grid, P_curve, "--", color="#111827", lw=1.4, label=r"$B_0 \to \infty$ longitudinal plateau $P(k)$")
    ax1.axvline(1.0, color="#475569", ls="-.", lw=1.0)
    ax1.annotate("Cutoff $k_J = 1$ fixed", xy=(1.0, 0.0), xytext=(0.62, 0.08),
                 arrowprops=dict(arrowstyle="->", color="#475569", lw=0.9), fontsize=8.5)
    ax1.set_xlim(0.0, 1.05)
    ax1.set_ylim(-0.01, 0.76)
    ax1.set_xlabel(r"Along-field wavenumber $k$")
    ax1.set_ylabel(r"Squared growth rate $s^2$")
    ax1.set_title(r"(a) Field slows growth but never shifts $k_J = 1$")
    ax1.grid(True, ls=":", alpha=0.35)
    ax1.legend(loc="upper right", frameon=True, framealpha=0.92)

    # Panel (b): Two-sided sandwich at k = 0.50
    k = 0.50
    m, C, P, g, D, _ = params(k)
    t_grid = np.logspace(-1.5, 2.5, 50)
    r_vals = np.array([spitzer_jacobi_eigs(k, float(tv), M=35)[0] for tv in t_grid])
    U_vals = P / m - C * t_grid
    L_vals = U_vals - D
    rL = R_root(P, g, L_vals)
    rU = R_root(P, g, U_vals)
    asym = P + (g**2) / (C * t_grid)

    ax2.fill_between(t_grid, rL, rU, color="#0d9488", alpha=0.22, label=r"Two-mode sandwich $[R(L), R(U)]$")
    ax2.semilogx(t_grid, r_vals, "-", color="#111827", lw=1.8, label=r"Gauss-Jacobi $r(t)$ ($M=35$)")
    ax2.semilogx(t_grid, asym, "--", color="#b45309", lw=1.2, label=r"$P + g^2/(Ct)$ leading curve")
    ax2.axhline(P, color="#64748b", ls=":", lw=1.1, label=r"Plateau $P = 5/12$")
    ax2.set_xscale("log")
    ax2.set_xlim(t_grid[0], t_grid[-1])
    ax2.set_ylim(0.410, 0.525)
    ax2.set_xlabel(r"Magnetic field strength $t = B_0^2$")
    ax2.set_ylabel(r"Squared growth rate $r(t)$")
    ax2.set_title(r"(b) Two-mode enclosure and $O(t^{-1})$ tail at $k = 0.50$")
    ax2.grid(True, which="both", ls=":", alpha=0.35)
    ax2.legend(loc="upper right", frameon=True, framealpha=0.92)

    fig.tight_layout()
    for ext in ("pdf", "png"):
        out = OUT_DIR / f"fig1_spitzer_intro.{ext}"
        kwargs = {"bbox_inches": "tight"}
        if ext == "png":
            kwargs["dpi"] = 220
        fig.savefig(out, **kwargs)
        print("Wrote", out)
    plt.close(fig)


if __name__ == "__main__":
    main()
