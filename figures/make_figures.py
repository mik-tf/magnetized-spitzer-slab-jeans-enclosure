#!/usr/bin/env python3
"""Generate publication figures for the magnetized Spitzer isothermal slab paper
from the exact Gauss-Jacobi spectral basis (M=35) and closed-form enclosure bounds.

Outputs:
  figures/fig1_spitzer_enclosure.pdf (and .png)
  figures/fig2_dispersion_and_slope.pdf (and .png)
"""
from pathlib import Path
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "code"))
from verify_spitzer_spectral import spitzer_jacobi_eigs, params, R_root

FIG_DIR = Path(__file__).resolve().parent

plt.rcParams.update({
    "font.family": "serif",
    "font.size": 9.5,
    "axes.labelsize": 10,
    "axes.titlesize": 10.2,
    "legend.fontsize": 7.8,
    "xtick.labelsize": 8.5,
    "ytick.labelsize": 8.5,
    "axes.linewidth": 0.8,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
})


def save_both(fig, stem: str):
    for ext in ("pdf", "png"):
        out = FIG_DIR / f"{stem}.{ext}"
        kwargs = {"bbox_inches": "tight"}
        if ext == "png":
            kwargs["dpi"] = 220
        fig.savefig(out, **kwargs)
        print("Wrote", out)
    plt.close(fig)


def make_fig1():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.6, 4.1))

    # Panel (a): Two-sided enclosure at k = 0.50 across t in [0.01, 1000]
    k = 0.50
    m, C, P, g, D, a = params(k)
    P_plat = P * (1.0 + 1.0 / m)
    t_grid = np.logspace(-2, 3, 60)
    r_vals = np.array([spitzer_jacobi_eigs(k, float(tv), M=35)[0] for tv in t_grid])
    U_vals = P / m - C * t_grid
    L_vals = U_vals - D
    rL_vals = R_root(P, g, L_vals)
    rU_vals = R_root(P, g, U_vals)
    r0, _, _ = spitzer_jacobi_eigs(k, 0.0, M=35)

    ax1.fill_between(t_grid, rL_vals, rU_vals, color="#0d9488", alpha=0.22, label=r"Certified band $[R(L), R(U)]$")
    ax1.semilogx(t_grid, rU_vals, "--", color="#0f766e", lw=1.2, label=r"Upper bound $R(U)$")
    ax1.semilogx(t_grid, rL_vals, ":", color="#0369a1", lw=1.4, label=r"Lower bound $R(L)$")
    ax1.semilogx(t_grid, r_vals, "-", color="#1e293b", lw=1.8, label=r"Gauss-Jacobi $r(t)$ ($M=35$)")
    ax1.axhline(P, color="#b45309", ls="-.", lw=1.1, label=rf"Plateau $P = {P:.4f}$")
    ax1.axhline(P_plat, color="#64748b", ls=":", lw=1.0, label=rf"Hydro ceiling $P(1+1/m) = {P_plat:.4f}$")
    ax1.plot([0.01], [r0], "o", color="#dc2626", ms=5.5, zorder=5, clip_on=False, label=rf"$r(0) \approx {r0:.4f}$ (at $t=0$)")

    ax1.set_xscale("log")
    ax1.set_xlim(0.01, 1000.0)
    ax1.set_ylim(0.405, 0.655)
    ax1.set_xlabel(r"Magnetic field parameter $t = B_0^2$")
    ax1.set_ylabel(r"Squared growth rate $r(t) = s^2$")
    ax1.set_title(r"(a) Matched two-sided enclosure at $k = 0.50$")
    ax1.grid(True, which="both", ls=":", alpha=0.35)
    ax1.legend(loc="upper right", frameon=True, framealpha=0.92)

    # Panel (b): Rescaled first correction t*(r(t) - P) -> g^2/C
    t_asym = np.logspace(-0.5, 3, 55)
    styles = [
        (0.20, "#1d4ed8", "-"),
        (0.50, "#0f766e", "-"),
        (0.75, "#b45309", "-"),
    ]
    for kv, col, ls in styles:
        mk, Ck, Pk, gk, Dk, ak = params(kv)
        target = (gk**2) / Ck
        rescaled = np.array([float(tv) * (spitzer_jacobi_eigs(kv, float(tv), M=35)[0] - Pk) for tv in t_asym])
        Tk = Ck * t_asym
        lo_band = target - (gk**2) * (ak + Dk + (gk**2) / Tk) / (Ck * Tk)
        ax2.fill_between(t_asym, np.maximum(0.0, lo_band), target, color=col, alpha=0.14)
        ax2.semilogx(t_asym, rescaled, ls, color=col, lw=1.7, label=rf"$k={kv:.2f}$ ($g^2/C={target:.5f}$)")
        ax2.axhline(target, color=col, ls="--", lw=0.9, alpha=0.75)

    ax2.set_xscale("log")
    ax2.set_xlim(t_asym[0], t_asym[-1])
    ax2.set_ylim(0.0, 0.014)
    ax2.set_xlabel(r"Magnetic field parameter $t = B_0^2$")
    ax2.set_ylabel(r"Rescaled shift $t\,[r(t) - P]$")
    ax2.set_title(r"(b) Leading $O(t^{-1})$ coefficient $g^2/C$ and certified band")
    ax2.grid(True, which="major", ls=":", alpha=0.35)
    ax2.legend(loc="lower right", frameon=True, framealpha=0.92)

    fig.tight_layout()
    save_both(fig, "fig1_spitzer_enclosure")


def make_fig2():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.6, 4.1))

    # Panel (a): Dispersion curves r(k; t) across k in (0, 1]
    k_grid = np.linspace(0.02, 0.995, 45)
    P_curve = k_grid * (1.0 - k_grid) * (k_grid + 2.0) / (k_grid + 1.0)
    plat_curve = P_curve * (1.0 + 1.0 / (2.0 * k_grid + 3.0))

    ax1.plot(k_grid, plat_curve, ":", color="#64748b", lw=1.2, label=r"Upper bound $P(1 + 1/m)$")
    for tv, col, lbl in [
        (0.0, "#dc2626", r"$t = 0$ (unmagnetized)"),
        (0.5, "#d97706", r"$t = 0.5$"),
        (2.0, "#0d9488", r"$t = 2.0$"),
        (10.0, "#1d4ed8", r"$t = 10.0$"),
    ]:
        rv = np.array([spitzer_jacobi_eigs(float(kv), tv, M=35)[0] for kv in k_grid])
        ax1.plot(k_grid, rv, "-", color=col, lw=1.6, label=lbl)
    ax1.plot(k_grid, P_curve, "--", color="#111827", lw=1.4, label=r"$t \to \infty$ plateau $P(k)$")
    ax1.axvline(1.0, color="#475569", ls="-.", lw=1.0)
    ax1.plot([1.0], [0.0], "o", color="#111827", ms=4.5, zorder=5)
    ax1.annotate(r"$k_J = 1$", xy=(1.0, 0.0), xytext=(0.82, 0.07),
                 arrowprops=dict(arrowstyle="->", color="#475569", lw=0.9), fontsize=8.5)

    ax1.set_xlim(0.0, 1.06)
    ax1.set_ylim(-0.02, 0.82)
    ax1.set_xlabel(r"Along-field wavenumber $k$")
    ax1.set_ylabel(r"Maximal squared growth rate $r(k, t)$")
    ax1.set_title(r"(a) Dispersion curves and field-invariant cutoff $k_J = 1$")
    ax1.grid(True, ls=":", alpha=0.35)
    ax1.legend(loc="upper right", frameon=True, framealpha=0.92)

    # Panel (b): Remainder error |r(t) - (P + g^2/(Ct))| vs bound on log-log scale
    t_log = np.logspace(0.0, 2.5, 45)
    for kv, col in [(0.20, "#1d4ed8"), (0.50, "#0f766e"), (0.75, "#b45309")]:
        mk, Ck, Pk, gk, Dk, ak = params(kv)
        Tk = Ck * t_log
        err_exact = np.array([
            abs(spitzer_jacobi_eigs(kv, float(tv), M=35)[0] - (Pk + (gk**2) / (Ck * float(tv))))
            for tv in t_log
        ])
        err_bound = (gk**2) * (ak + Dk + (gk**2) / Tk) / (Tk**2)
        ax2.loglog(t_log, err_exact, "-", color=col, lw=1.7, label=rf"$k={kv:.2f}$ $M=35$ $|r - P - g^2/(Ct)|$")
        ax2.loglog(t_log, err_bound, "--", color=col, lw=1.1, alpha=0.85, label=rf"$k={kv:.2f}$ proved $O(t^{{-2}})$ cap")

    ax2.set_xlim(1.0, 316.2)
    ax2.set_xlabel(r"Magnetic field parameter $t = B_0^2$")
    ax2.set_ylabel(r"Remainder magnitude")
    ax2.set_title(r"(b) Exact $O(t^{-2})$ remainder scaling and proved upper bound")
    ax2.grid(True, which="major", ls=":", alpha=0.35)
    ax2.legend(loc="lower left", fontsize=7.1, frameon=True, framealpha=0.92)

    fig.tight_layout()
    save_both(fig, "fig2_dispersion_and_slope")


if __name__ == "__main__":
    make_fig1()
    make_fig2()
