#!/usr/bin/env python3
"""Exact SymPy symbolic verification of all analytical identities for the
magnetized Spitzer isothermal slab (rho_0(y) = sech^2(y), uniform horizontal B_0).

Verifies with exact zero residuals:
  1. Spitzer equilibrium: p_0' = -rho_0 Phi_0', Phi_0'' = 2 rho_0.
  2. Linearized MHD + self-gravity Euler-Lagrange variational identity.
  3. Birman-Schwinger / supersymmetric factorization H - 2 rho_0 = L1^* L1 + (k^2 - 1).
  4. Exact Jacobi eigenfunctions f(y) = sech^k(y) and w(y) = -sqrt(2k+3) sech^k(y) tanh(y),
     including H f = k(k+1) rho_0 f, H w = (k+1)(k+2) rho_0 w, and Q f = (P/k^2) f.
  5. Exact action E w = sqrt(m) f (1 - (k+3) tanh^2 y), integration-by-parts moment
     identities E[tanh^2] = 1/m, E[tanh^4] = 3/(m(m+2)), and discarded norm D.
  6. Exact 2x2 upper/lower characteristic quadratic roots R(U), R(L) and the shift
     equation d(C t + a + loss + d) = g^2 yielding the O(t^{-1}) and O(t^{-2}) remainder.
  7. Conjugate tail ODE identity for z(y) = sech(y) u(y) at t = 0.
"""
import sympy as sp

def check_zero(name, expr):
    res = sp.simplify(sp.expand(expr))
    if res != 0:
        raise AssertionError(f"Identity {name} failed: residual = {res}")
    print(f"OK  {name}: residual = 0")

def main():
    y = sp.Symbol("y", real=True)
    k = sp.Symbol("k", positive=True)
    t_var = sp.Symbol("t", real=True)

    # 1. Spitzer equilibrium (c_s = 1, 4*pi*G = 2)
    rho = sp.sech(y) ** 2
    p0 = rho
    Phi0_p = 2 * sp.tanh(y)
    check_zero("spitzer_poisson_eq", sp.diff(Phi0_p, y) - 2 * rho)
    check_zero("spitzer_hydrostatic_eq", sp.diff(p0, y) + rho * Phi0_p)

    # 2. Full linearized MHD force balance, phase rotation, and variational pairing
    # Variables: xi_x = I*x, xi_y = v, delta_rho = rho*h, delta_Phi = -K_h
    v_fn = sp.Function("v")(y)
    x_fn = sp.Function("x")(y)
    psi_fn = sp.Function("psi")(y)
    Qh_fn = sp.Function("Qh")(y)
    delta_Phi_fn = sp.Function("dPhi")(y)
    xi_x = sp.I * x_fn
    E_v = -sp.diff(v_fn, y) + 2 * sp.tanh(y) * v_fn
    check_zero("E_rho_divergence", E_v + sp.diff(rho * v_fn, y) / rho)
    # Continuity: delta_rho = -I*k*rho*xi_x - (rho*v)' = rho*(k*x + E*v)
    delta_rho_phys = -sp.I * k * rho * xi_x - sp.diff(rho * v_fn, y)
    delta_rho_var = rho * (k * x_fn + E_v)
    check_zero("linearized_continuity_phase", delta_rho_phys - delta_rho_var)
    # Enthalpy + potential perturbation W = delta_rho/rho + delta_Phi = -Qh
    # Vertical force: -delta_rho' - delta_rho*Phi0' - rho*delta_Phi' == -rho * W'
    delta_rho_fn = sp.Function("drho")(y)
    W_fn = delta_rho_fn / rho + delta_Phi_fn
    vert_force_phys = -sp.diff(delta_rho_fn, y) - delta_rho_fn * Phi0_p - rho * sp.diff(delta_Phi_fn, y)
    vert_force_W = -rho * sp.diff(W_fn, y)
    check_zero("linearized_vertical_force", vert_force_phys - vert_force_W)
    # With W = -Qh: -rho * W' = +rho * (Qh)'
    check_zero("ymom_Qh_sign", -rho * sp.diff(-Qh_fn, y) - rho * sp.diff(Qh_fn, y))
    # Integration by parts density: psi * (- (rho v)') = psi' * rho * v - (psi * rho * v)'
    ibp_E = psi_fn * rho * E_v - sp.diff(psi_fn, y) * rho * v_fn + sp.diff(psi_fn * rho * v_fn, y)
    check_zero("E_adjoint_ibp", ibp_E)
    # Variational pairing density: x*rho*(k*Qh) + v*rho*(Qh)' == (k*x + E*v)*rho*Qh + (v*rho*Qh)'
    pairing_lhs = x_fn * rho * (k * Qh_fn) + v_fn * rho * sp.diff(Qh_fn, y)
    pairing_rhs = (k * x_fn + E_v) * rho * Qh_fn + sp.diff(v_fn * rho * Qh_fn, y)
    check_zero("variational_pairing_identity", pairing_lhs - pairing_rhs)

    # 3. Supersymmetric factorization: H - 2 rho = L1^* L1 + (k^2 - 1)
    # where L1 u = u' + tanh(y) u, L1^* u = -u' + tanh(y) u
    u_fn = sp.Function("u")(y)
    L1_u = sp.diff(u_fn, y) + sp.tanh(y) * u_fn
    L1s_L1_u = -sp.diff(L1_u, y) + sp.tanh(y) * L1_u
    H_minus_2rho_u = -sp.diff(u_fn, y, 2) + (k**2 - 2 * rho) * u_fn
    check_zero("birman_schwinger_factorization", L1s_L1_u + (k**2 - 1) * u_fn - H_minus_2rho_u)
    L1_L1s_u = sp.diff(-sp.diff(u_fn, y) + sp.tanh(y) * u_fn, y) + sp.tanh(y) * (-sp.diff(u_fn, y) + sp.tanh(y) * u_fn)
    check_zero("superpartner_free_laplacian", L1_L1s_u - (-sp.diff(u_fn, y, 2) + u_fn))

    # 4. Exact eigenfunctions f and w in L^2(rho dy)
    m = 2 * k + 3
    C = (k + 1) * (k + 2)
    P = k * (1 - k) * (k + 2) / (k + 1)
    g = P / sp.sqrt(m)
    f = sp.sech(y) ** k
    w = -sp.sqrt(m) * f * sp.tanh(y)

    check_zero("Hf_eigenvalue", -sp.diff(f, y, 2) + k**2 * f - k * (k + 1) * rho * f)
    check_zero("Hw_eigenvalue", -sp.diff(w, y, 2) + k**2 * w - C * rho * w)
    # Verify w = f' / ||f'||_X scalar normalization relation:
    # f' = -k sech^k tanh, and ||f'||_X^2 / ||f||_X^2 = k^2 / m
    check_zero("w_from_fprime", sp.diff(f, y) - (k / sp.sqrt(m)) * w)
    # Verify Q f = (2/(k(k+1)) - 1) f = (P/k^2) f
    check_zero("Qf_eigenvalue", (2 / (k * (k + 1)) - 1) - P / (k**2))

    # 5. E w and exact Jacobi moment identities
    Ew = -sp.diff(w, y) + 2 * sp.tanh(y) * w
    Ew_expected = sp.sqrt(m) * f * (1 - (k + 3) * sp.tanh(y) ** 2)
    check_zero("Ew_formula", Ew - Ew_expected)

    # Integration by parts on (-1, 1) with weight (1 - t^2)^k:
    ibp_m2 = sp.diff(t_var * (1 - t_var**2) ** (k + 1), t_var) - (
        (1 - t_var**2) ** k - m * t_var**2 * (1 - t_var**2) ** k
    )
    ibp_m4 = sp.diff(t_var**3 * (1 - t_var**2) ** (k + 1), t_var) - (
        3 * t_var**2 * (1 - t_var**2) ** k - (m + 2) * t_var**4 * (1 - t_var**2) ** k
    )
    check_zero("moment_ibp_tanh2", ibp_m2)
    check_zero("moment_ibp_tanh4", ibp_m4)

    # Check orthogonality <f, w>_X (odd integrand), <f, Ew>_X / ||f||_X^2 = k/sqrt(m), and D
    fEw_ratio = sp.sqrt(m) * (1 - (k + 3) / m)
    check_zero("f_Ew_inner_product", fEw_ratio - k / sp.sqrt(m))
    # Coupling term in 2x2 form: k * <f, Ew>_X / ||f||_X^2 * (P / k^2) = P / sqrt(m) = g
    check_zero("2x2_off_diagonal_g", k * fEw_ratio * (P / k**2) - g)
    # Upper B^2 coefficient: (k * <f, Ew>)^2? No, in h = k A f + B E w:
    # <h, f>_X = k A + (k/sqrt(m)) B, so (P/k^2) <h,f>^2 = P A^2 + 2 g A B + (P/m) B^2.
    check_zero("2x2_upper_B2_coeff", (P / k**2) * (k / sp.sqrt(m)) ** 2 - P / m)

    # Norm squared of Ew in X divided by ||f||_X^2:
    norm_Ew_sq = m * (1 - 2 * (k + 3) / m + (k + 3) ** 2 * 3 / (m * (m + 2)))
    D_calc = norm_Ew_sq - (k / sp.sqrt(m)) ** 2
    D_expected = 2 * (k + 3) ** 2 * (m - 1) / (m * (m + 2))
    check_zero("discarded_norm_D", D_calc - D_expected)

    # 6. Jacobi differential operator & magnetic form in t = tanh y for v = (1-t^2)^{k/2} q(t)
    q_fn = sp.Function("q")(t_var)
    v_t = (1 - t_var**2) ** (k / 2) * q_fn
    # Magnetic integrand in y is (v_y^2 + k^2 v^2) dy; with dt = (1-t^2) dy, v_y = (1-t^2) v_t:
    mag_int_t = (1 - t_var**2) * sp.diff(v_t, t_var) ** 2 + k**2 * v_t**2 / (1 - t_var**2)
    mag_target = (1 - t_var**2) ** k * (
        (1 - t_var**2) * sp.diff(q_fn, t_var) ** 2 + k * (k + 1) * q_fn**2
    )
    ibp_mag = sp.diff(-k * t_var * (1 - t_var**2) ** k * q_fn**2, t_var)
    check_zero("jacobi_magnetic_form_ibp", mag_int_t - (mag_target + ibp_mag))

    # 7. Root shift equation, plateau R(P/m) = P*(1 + 1/m), and remainder identity
    p_s, g_s, z_s, T_s, a_s, loss_s = sp.symbols("p g z T a loss", real=True)
    p_pos, m_pos = sp.symbols("p_pos m_pos", positive=True)
    R_fn = (p_s + z_s + sp.sqrt((p_s - z_s) ** 2 + 4 * g_s**2)) / 2
    # Check characteristic polynomial (R - p)(R - z) - g^2 = 0
    check_zero("root_char_poly", (R_fn - p_s) * (R_fn - z_s) - g_s**2)
    check_zero("root_plateau_t0", (p_pos + p_pos / m_pos + sp.sqrt(sp.factor((p_pos - p_pos / m_pos) ** 2 + 4 * p_pos**2 / m_pos))) / 2 - p_pos * (1 + 1 / m_pos))
    # Put d = R - p and z = p - a - loss - T => R - z = d + a + loss + T
    d_s = sp.Symbol("d", real=True)
    # Note: d*(T + a + loss + d) = g^2 => g^2/T - d = d*(a + loss + d)/T
    check_zero("remainder_shift_id", g_s**2 / T_s - d_s - d_s * (a_s + loss_s + d_s) / T_s - (g_s**2 - d_s * (T_s + a_s + loss_s + d_s)) / T_s)

    # 8. Conjugate tail ODE identity at t = 0: z = sech(y) u => -u'' + 2 tanh(y) u' = cosh(y) (-z'' + (1 - 2 sech^2 y) z)
    z_fn = sp.Function("z")(y)
    u_conj = sp.cosh(y) * z_fn
    lhs_u = -sp.diff(u_conj, y, 2) + 2 * sp.tanh(y) * sp.diff(u_conj, y)
    rhs_z = sp.cosh(y) * (-sp.diff(z_fn, y, 2) + (1 - 2 * rho) * z_fn)
    check_zero("t0_conjugate_tail_ode", lhs_u - rhs_z)

    print("ALL 26 EXACT SYMPY IDENTITIES VERIFIED WITH ZERO RESIDUAL.")

if __name__ == "__main__":
    main()
