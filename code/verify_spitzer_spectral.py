#!/usr/bin/env python3
"""Independent high-precision spectral & PDE cross-check for the magnetized
Spitzer isothermal slab (rho_0(y) = sech^2(y), horizontal B_0, t = B_0^2).

Cross-checks:
  1. Exact Gauss-Jacobi trial matrix (contains f and w exactly at M >= 2)
     across M = 20, 35, 50 to confirm nested spectral convergence, with
     extended-precision (long double) Rayleigh refinement at high t.
  2. Independent direct physical finite-difference MHD eigensolver on [-L, L]
     confirming r_FD approx r_Jacobi across 9 (k, t) checks.
  3. 49-point parameter sweep k in {0.05, 0.10, 0.25, 0.50, 0.75, 0.90, 0.95} and
     t in {0, 0.01, 0.1, 1, 10, 100, 1000}, checking:
       - unique simple positive eigenvalue r(t) > 0 (second eigenvalue <= 0),
       - strict decrease in t (including forward slope check at t = 0),
       - P < R(L) <= r(t) <= R(U) <= P*(1 + 1/m),
       - -g^2*(a + D + g^2/(Ct))/(Ct)^2 <= r(t) - (P + g^2/(Ct)) <= 0 for t > 0.
  4. Cutoff verification: k in {1.00, 1.05, 1.50} has sup_spec <= 1e-12.
"""
import math
import sys
import numpy as np


def _gegenbauer_jacobi_quad_and_basis(n_quad, n_modes, k):
    """Pure-NumPy symmetric Jacobi (alpha = beta = k) Golub-Welsch quadrature
    and orthonormal polynomials Q_n(tau), Q_n'(tau) with weight (1 - tau^2)^k.
    Avoids external scipy dependencies.
    """
    mu0 = math.sqrt(math.pi) * math.gamma(k + 1.0) / math.gamma(k + 1.5)
    idx = np.arange(1, n_quad, dtype=float)
    beta = np.sqrt(idx * (idx + 2.0 * k) / ((2.0 * idx + 2.0 * k - 1.0) * (2.0 * idx + 2.0 * k + 1.0)))
    J = np.diag(beta, 1) + np.diag(beta, -1)
    xg, evecs = np.linalg.eigh(J)
    wg = mu0 * (evecs[0, :] ** 2)

    Qn = np.zeros((n_modes, len(xg)))
    dQn = np.zeros((n_modes, len(xg)))
    Qn[0] = 1.0 / math.sqrt(mu0)
    for n in range(n_modes - 1):
        b_next = math.sqrt((n + 1.0) * (n + 1.0 + 2.0 * k) / ((2.0 * n + 2.0 * k + 1.0) * (2.0 * n + 2.0 * k + 3.0)))
        b_prev = 0.0 if n == 0 else math.sqrt(n * (n + 2.0 * k) / ((2.0 * n + 2.0 * k - 1.0) * (2.0 * n + 2.0 * k + 1.0)))
        q_prev = 0.0 if n == 0 else Qn[n - 1]
        dq_prev = 0.0 if n == 0 else dQn[n - 1]
        Qn[n + 1] = (xg * Qn[n] - b_prev * q_prev) / b_next
        dQn[n + 1] = (Qn[n] + xg * dQn[n] - b_prev * dq_prev) / b_next
    return xg, wg, Qn, dQn


def spitzer_jacobi_eigs_detail(k, t_val, M=35):
    """Exact Gauss-Jacobi Galerkin matrix for max <h, Q h>_X - t <v, H v>_dy.
    Since E maps degree <= M-1 to degree <= M, we expand E on M+1 Jacobi modes
    so the quadratic form is exact on the nested trial space (zero truncation error).
    Uses extended-precision (longdouble) Rayleigh refinement on the top eigenvector
    to prevent O(eps * t * M^2) eigensolver rounding loss at large t.
    """
    M_out = M + 1
    xg, wg, Qn, dQn = _gegenbauer_jacobi_quad_and_basis(M_out + 25, M_out, k)
    EQn = -(1.0 - xg**2)[None, :] * dQn[:M] + (k + 2.0) * xg[None, :] * Qn[:M]
    # E_rect has shape (M+1, M): exact representation of E on span(phi_0..phi_{M-1})
    E_rect = (Qn * wg[None, :]) @ EQn.T

    n_out = np.arange(M_out, dtype=float)
    H_out = (n_out + k) * (n_out + k + 1.0)
    Q_out = 2.0 / H_out - 1.0
    Q_rect = np.diag(Q_out)
    Q_sub = np.diag(Q_out[:M])
    H_sub = H_out[:M]

    M_xx = (k**2) * Q_sub
    M_xv = k * Q_sub @ E_rect[:M, :]
    M_vv = E_rect.T @ Q_rect @ E_rect - t_val * np.diag(H_sub)
    A = np.block([[M_xx, M_xv], [M_xv.T, M_vv]])
    ev, vecs = np.linalg.eigh(A)
    u = vecs[:, -1]
    res_norm = float(np.linalg.norm(A @ u - ev[-1] * u))
    assert res_norm < 1e-8 * max(1.0, float(np.linalg.norm(A))), f"Eigensolver residual too large: {res_norm}"

    # Split extended-precision Rayleigh quotient avoids -t*H matrix cancellation
    x_ld = u[:M].astype(np.longdouble)
    v_ld = u[M:].astype(np.longdouble)
    E_ld = E_rect.astype(np.longdouble)
    Q_ld = Q_out.astype(np.longdouble)
    H_ld = H_sub.astype(np.longdouble)
    h_full = E_ld @ v_ld
    h_full[:M] += np.longdouble(k) * x_ld
    qh = np.sum(Q_ld * (h_full ** 2))
    mag = np.longdouble(t_val) * np.sum(H_ld * (v_ld ** 2))
    nrm2 = np.sum(x_ld ** 2) + np.sum(v_ld ** 2)
    r_top_ld = (qh - mag) / nrm2
    return float(r_top_ld), float(ev[-2]), E_rect[:M, :], r_top_ld, res_norm


def spitzer_jacobi_eigs(k, t_val, M=35):
    r_top, r_sec, E_sub, _, _ = spitzer_jacobi_eigs_detail(k, t_val, M=M)
    return r_top, r_sec, E_sub


def solve_fd_mhd(k, t_val, L=8.0, N=240):
    """Independent direct physical FD solver of linearized MHD equations on [-L, L]
    with outgoing Poisson Robin BCs (phi' +- k phi = 0 at +-L).
    """
    y = np.linspace(-L, L, N)
    dy = y[1] - y[0]
    rho = 1.0 / np.cosh(y) ** 2
    rlogp = -2.0 * np.tanh(y)
    M_in = N - 2
    D1 = (np.eye(M_in, k=1) - np.eye(M_in, k=-1)) / (2.0 * dy)
    D2 = (-2.0 * np.eye(M_in) + np.eye(M_in, k=1) + np.eye(M_in, k=-1)) / (dy**2)
    P_phi = D2 - k**2 * np.eye(M_in)
    c_rb = 1.0 / (1.0 + k * dy)
    P_phi[0, 0] += c_rb / (dy**2)
    P_phi[-1, -1] += c_rb / (dy**2)
    P_inv = np.linalg.inv(P_phi)

    P_v = D2 - k**2 * np.eye(M_in)
    R_mat = np.diag(rho[1:-1])
    RL = np.diag(rlogp[1:-1])
    S_op = np.eye(M_in) + 2.0 * P_inv @ R_mat
    W_u = -S_op
    W_v = -S_op @ (D1 + RL)

    A_11 = k**2 * W_u
    A_12 = k**2 * W_v
    A_21 = -D1 @ W_u
    A_22 = -D1 @ W_v + np.diag(t_val / rho[1:-1]) @ P_v
    A = np.block([[A_11, A_12], [A_21, A_22]])
    ev = np.linalg.eigvals(A)
    ev_pos = ev[ev.real > 1e-6]
    assert np.all(np.abs(ev_pos.imag) < 1e-10), f"Unexpected complex growing eigenvalue: {ev_pos}"
    pos = np.sort(ev_pos.real)[::-1]
    return pos


def params(k):
    m = 2.0 * k + 3.0
    C = (k + 1.0) * (k + 2.0)
    P = k * (1.0 - k) * (k + 2.0) / (k + 1.0)
    g = P / np.sqrt(m)
    D = 2.0 * (k + 3.0) ** 2 * (m - 1.0) / (m * (m + 2.0))
    a = P - P / m
    return m, C, P, g, D, a


def R_root(P, g, z):
    delta = P - z
    return P + 2.0 * (g ** 2) / (delta + np.sqrt(delta ** 2 + 4.0 * g ** 2))


def main():
    print(f"Environment: Python {sys.version.split()[0]}, NumPy {np.__version__} (pure-NumPy Golub-Welsch)")
    print("=== 1. Basis convergence check (M=20, 35, 50) ===")
    for k in [0.1, 0.5, 0.9]:
        for t_val in [0.0, 1.0, 100.0]:
            r20, _, _, _, _ = spitzer_jacobi_eigs_detail(k, t_val, M=20)
            r35, _, _, _, _ = spitzer_jacobi_eigs_detail(k, t_val, M=35)
            r50, _, _, _, _ = spitzer_jacobi_eigs_detail(k, t_val, M=50)
            diff = abs(r50 - r35)
            tol = 5e-5 if t_val == 0.0 else 1e-10
            assert r20 <= r35 + 1e-10 and r35 <= r50 + 1e-10, f"Non-monotone nested Galerkin at k={k}, t={t_val}: {r20}, {r35}, {r50}"
            assert diff < tol, f"Convergence gap at k={k}, t={t_val}: {diff}"
            print(f"  k={k:.2f}, t={t_val:5.1f}: r20={r20:.12f}, r35={r35:.12f}, r50={r50:.12f}, |r50-r35|={diff:.2e}")

    print("\n=== 2. Independent direct physical FD PDE vs Jacobi variational solver (9 checks) ===")
    for k in [0.25, 0.50, 0.75]:
        for t_val in [0.0, 1.0, 10.0]:
            r_jac, r_sec, _, _, _ = spitzer_jacobi_eigs_detail(k, t_val, M=35)
            fd_pos = solve_fd_mhd(k, t_val, L=8.0, N=240)
            assert len(fd_pos) == 1, f"FD found {len(fd_pos)} positive modes at k={k}, t={t_val}"
            rel_err = abs(fd_pos[0] - r_jac) / r_jac
            assert rel_err < 2e-3, f"FD mismatch at k={k}, t={t_val}: {fd_pos[0]} vs {r_jac}"
            print(f"  k={k:.2f}, t={t_val:4.1f}: r_Jacobi={r_jac:.8f}, r_FD={fd_pos[0]:.8f}, rel_err={rel_err:.2e}")

    print("\n=== 3. 49-point (k, t) grid enclosure, monotonicity, and O(t^-1) remainder ===")
    k_grid = [0.05, 0.10, 0.25, 0.50, 0.75, 0.90, 0.95]
    t_grid = [0.0, 0.01, 0.1, 1.0, 10.0, 100.0, 1000.0]
    for k in k_grid:
        m, C, P, g, D, a = params(k)
        r_prev = 1e9
        print(f"\n  k={k:.2f} | m={m:.2f}, C={C:.4f}, P={P:.8f}, g={g:.8f}, D={D:.8f}, g^2/C={g**2/C:.8f}")
        for t_val in t_grid:
            r_top, r_sec, E_mat, r_top_ld, _ = spitzer_jacobi_eigs_detail(k, t_val, M=35)
            assert abs(abs(E_mat[0, 1]) - k / np.sqrt(m)) < 1e-13
            assert r_sec <= 1e-12, f"Second mode positive: {r_sec}"
            assert r_top < r_prev, f"Not strictly decreasing at k={k}, t={t_val}"
            r_prev = r_top
            U = P / m - C * t_val
            L = U - D
            rL = R_root(P, g, L)
            rU = R_root(P, g, U)
            assert P < rL <= r_top + 1e-13, f"Lower bound failed at k={k}, t={t_val}: {rL} vs {r_top}"
            assert r_top <= rU + 1e-13 <= P * (1.0 + 1.0 / m) + 1e-13, f"Upper bound failed at k={k}, t={t_val}: {r_top} vs {rU}"
            if t_val > 0:
                T = C * t_val
                d_r = float(r_top_ld - np.longdouble(P))
                rem = d_r - (g**2) / T
                rem_lo = -(g**2) * (a + D + g**2 / T) / (T**2)
                assert rem_lo - 1e-13 <= rem <= 1e-13, f"Remainder fail at k={k}, t={t_val}: {rem_lo} <= {rem} <= 0"
                print(
                    f"    t={t_val:6.2f}: R(L)={rL:.8f} <= r={r_top:.8f} <= R(U)={rU:.8f} "
                    f"| err={rem:+.3e} in [{rem_lo:.3e}, 0] | t*(r-P)={t_val * d_r:.8f}"
                )
            else:
                r_dt, _, _, _, _ = spitzer_jacobi_eigs_detail(k, 1e-6, M=35)
                slope0 = (r_dt - r_top) / 1e-6
                assert slope0 < -1e-4, f"Zero slope at t=0: {slope0}"
                print(f"    t=  0.00: R(L)={rL:.8f} <= r={r_top:.8f} <= R(U)={rU:.8f} | r'(0+)~{slope0:.6f} < 0")

    # Tight high-t regression check for (k=0.95, t=1000)
    r95, _, _, r95_ld, res95 = spitzer_jacobi_eigs_detail(0.95, 1000.0, M=35)
    _, C95, P95, g95, _, _ = params(0.95)
    U95 = P95 / (2.0 * 0.95 + 3.0) - C95 * 1000.0
    rU95 = R_root(P95, g95, U95)
    assert r95 <= rU95, f"Strict upper bound failed at regression point (0.95, 1000): {r95} > {rU95}"
    print(f"\n  Regression (0.95, 1000): Rayleigh r={r95:.15f} <= R(U)={rU95:.15f} (res={res95:.2e})")

    print("\n=== 4. Cutoff verification (k >= 1 has zero growing modes) ===")
    for k in [1.0, 1.05, 1.5]:
        for t_val in [0.0, 1.0, 10.0]:
            r_top, _, _, _, _ = spitzer_jacobi_eigs_detail(k, t_val, M=35)
            assert r_top <= 1e-12, f"Unexpected growing mode at k={k}, t={t_val}: {r_top}"
            print(f"  k={k:.2f}, t={t_val:4.1f}: sup_spec={r_top:.3e} <= 1e-12 (stable within tolerance)")

    print("\nALL SPECTRAL AND PDE CROSS-CHECKS PASSED CLEANLY!")


if __name__ == "__main__":
    main()
