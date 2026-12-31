---
title: "Magnetized Spitzer Isothermal Slab: Rank-One Instability Uniqueness, Matched Two-Sided Enclosure, and Exact 1/t Coefficient"
author: "Michaël Perreault"
description: "A variational, spectral, Lean 4, and directed-rounding C99 proof of rank-one instability uniqueness, strict magnetic monotonicity, matched two-sided growth-rate enclosure, and an exact 1/t coefficient with O(1/t^2) remainder for the magnetized Spitzer isothermal self-gravitating slab."
date: "2026-12-31"
format: "article"
toc: false
mainfont: "Latin Modern Roman"
mainfontoptions: "SmallCapsFont=Latin Modern Roman Caps"
sansfont: "Latin Modern Sans"
monofont: "Latin Modern Mono"
greekfont: "cmunrm.otf"
greekfontoptions: "BoldFont=cmunbx.otf,ItalicFont=cmunti.otf,BoldItalicFont=cmunbi.otf"
header_footer_policy: "all"
footer: "© 2026 Michaël Perreault · CC BY 4.0"
pageof: true
date_footer: "YYYY-MM-DD"
header_title: "Magnetized Spitzer isothermal slab"
header-includes:
  - |
    ```{=latex}
    \usepackage{float}\floatplacement{figure}{H}
    \usepackage{needspace}
    \numberwithin{theorem}{section}\numberwithin{lemma}{section}
    \makeatletter\AtBeginDocument{\let\c@corollary\c@theorem\let\thecorollary\thetheorem}\makeatother
    ```
---

Michaël Perreault, ORCID 0009-0003-0017-7658, Independent researcher.

**Abstract.** We prove a sharp variational and spectral characterization of linear Jeans instability for the magnetized Spitzer isothermal self-gravitating slab with equilibrium density $\rho_0(y) = p_0(y) = \mathrm{sech}^2 y$ ($c_s = 1$, $4\pi G = 2$) threaded by a uniform horizontal magnetic field $B_0 \hat{x}$ ($t = B_0^2 \ge 0$, unit magnetic permeability). Rotating the horizontal Lagrangian phase reduces parallel perturbations proportional to $e^{i k x + s \tau}$ ($k > 0$) to maximizing the self-adjoint energy functional $\langle h, Q h \rangle_X - t\,b(v)$ over $\|x\|_X^2 + \|v\|_X^2 = 1$ in $X = L^2(\mathbb{R}, \rho_0\,dy)$, where $h = k x + E v$, $E v = -(\rho_0 v)'/\rho_0$, $b(v) = \|v'\|_{L^2}^2 + k^2\|v\|_{L^2}^2$, and $Q = 2 H^{-1}\rho_0 - I$. Supersymmetric factorization of $H - 2\rho_0$ and Birman-Schwinger transfer show that $Q$ has a single positive direction $f \propto \mathrm{sech}^k y$ for $0 < k < 1$ and none for $k \ge 1$, yielding a unique simple growing mode $r(t) = s^2 > 0$ on $(0, 1)$, field-invariant cutoff $k_J(B_0) = 1$, strict decrease $r'(t) < 0$ ($t > 0$), and an $H^1$-regular right derivative $r'(0^+) < 0$. Pairing $f$ with its magnetic eigenpartner $w = f'/\|f'\|_X$ proves the matched enclosure $P < R(L) \le r(t) \le R(U) \le P(1 + 1/m)$ for all $t \ge 0$ and $0 < k < 1$, plus the nonasymptotic remainder bound $-\frac{g^2(a + D + g^2/(Ct))}{(Ct)^2} \le r(t) - \left(P + \frac{g^2}{Ct}\right) \le 0$ for $t > 0$. Five core algebraic and operator inequalities are proved in Lean 4 without `sorry`, alongside 26 zero-residual symbolic checks, Gauss-Jacobi spectral checks, and a zero-libm C99 certifier (`-O0 == -O2 == UBSan`, zero FMA).

**Keywords.** Spitzer isothermal slab, Jeans instability, magnetohydrodynamics, Birman-Schwinger principle, Rayleigh-Ritz enclosure, asymptotic remainder, Lean 4, interval arithmetic.

**MSC 2020.** 76E25, 85A30, 34L15, 49R05.

*Version 1.0.1, 2026-12-31. DOI: [10.5281/zenodo.25822575](https://doi.org/10.5281/zenodo.25822575). Preprint. CC BY 4.0.*

# Introduction {#sec.intro}

The one-dimensional self-gravitating isothermal gas layer introduced by Spitzer [Spi42] and analyzed for gravitational stability by Ledoux [Led51] is a canonical equilibrium model for interstellar filaments and galactic disks. In dimensionless units where the isothermal sound speed is $c_s = 1$, the gravitational constant satisfies $4\pi G = 2$ (equivalently $2\pi G = 1$), and the equilibrium scale height is unity, the hydrostatic equilibrium takes the exact analytical form
$$\rho_0(y) = p_0(y) = \mathrm{sech}^2 y, \qquad \Phi_0'(y) = 2\tanh y, \qquad \Phi_0''(y) = 2\rho_0(y), \qquad y \in \mathbb{R}.$$
When threaded by a uniform horizontal magnetic field $\mathbf{B}_0 = B_0 \hat{x}$ ($t := B_0^2 \ge 0$, unit magnetic permeability), the unperturbed Lorentz force vanishes identically, so $\rho_0(y) = \mathrm{sech}^2 y$ remains an exact magnetohydrostatic equilibrium for every field strength $B_0 \ge 0$. In the astrophysical literature, Elmegreen and Elmegreen [EE78] studied pressure-bounded isothermal gas layers, Nakano [Nak88] examined magnetic stabilization of self-gravitating gaseous disks, Lubow and Pringle [LP93] analyzed gravitational stability of compressed gas slabs, Nagai, Inutsuka, and Miyama [NIM98] explained why the parallel critical wavenumber is field independent in the thick-layer limit: the magnetic parameter cancels from the marginal equations, while boundary motion can alter the cutoff in thin pressure-confined layers (their Section 3.2). For the infinite slab at $k = 1$ and $t > 0$, we deduce $v = 0$ on $\mathbb{R}$ from $Q \le 0$ and $t\,b(v) = 0$. Meanwhile, Durrive, Keppens, and Langer [DKL21] developed an MHD spectral framework for magnetized self-gravitating layers. In all of this literature, the unmagnetized cutoff $k_J = 1$, the invariance of the parallel critical wavenumber under uniform horizontal $B_0$, and the qualitative stabilizing effect of magnetic tension are classical context and are not claimed as discoveries here.

What has been lacking is a rigorous, closed-form, finite-field quantitative enclosure of the maximal squared growth rate $r(t) = s^2$ across the entire magnetic parameter range $t \in [0, \infty)$ paired with an explicit nonasymptotic $O(t^{-2})$ error bound around the strong-field $1/t$ expansion. In this paper, we formulate the exact variational energy principle in weighted density space $X = L^2(\mathbb{R}, \rho_0\,dy)$, prove rank-one positivity and simplicity of the growing mode, establish strict monotonicity down to $t = 0^+$ for $0 < k < 1$, and construct an explicit two-mode ($f, w$) Rayleigh-Ritz enclosure yielding both a closed-form finite-field sandwich and the exact $1/t$ coefficient with a computable $O(t^{-2})$ remainder band.

```{=latex}
\begin{theorem}[Rank-one instability uniqueness, matched two-sided enclosure, and exact $1/t$ coefficient with $O(t^{-2})$ remainder]\label{thm.main}
Consider linearized ideal isothermal magnetohydrodynamic perturbations proportional to $e^{i k x + s \tau}$ ($k > 0$, $s \in \mathbb{C}$) about the Spitzer equilibrium $\rho_0(y) = p_0(y) = \mathrm{sech}^2 y$ ($c_s = 1$, $4\pi G = 2$) with uniform horizontal magnetic field $\mathbf{B}_0 = B_0 \hat{x}$ and $t := B_0^2 \ge 0$ (unit magnetic permeability) on $y \in \mathbb{R}$. Set $r(t) := \sup \sigma(\mathcal{A}_t)$ to be the maximal squared growth rate of the self-adjoint energy operator $\mathcal{A}_t$ of Section~\ref{sec.variational}. Then:
\begin{enumerate}[label=(\arabic*)]
\item \textbf{Field-invariant cutoff, rank-one uniqueness, and magnetic monotonicity.} For every $t \ge 0$, the unstable mode count per complex parallel Fourier fiber $k > 0$ is $N_{\mathrm{unst}}(k, t) = \mathbf{1}_{(0,1)}(k)$: for $k \ge 1$ there are no growing modes ($\mathcal{A}_t \le 0$, with $r(t) = 0$ at $k = 1$), whereas for every $0 < k < 1$ there is a unique simple positive eigenvalue $r(t) > 0$ (yielding one exponentially growing mode $s = +\sqrt{r(t)}$ and one decaying partner $-\sqrt{r(t)}$). Moreover, for every $0 < k < 1$, the map $t \mapsto r(t)$ is strictly decreasing on $[0, \infty)$, with $r'(t) < 0$ for all $t > 0$ and a finite strictly negative right derivative $r'(0^+) < 0$ at $t = 0$.
\item \textbf{Matched two-sided finite-field enclosure.} For $0 < k < 1$, define
\[m := 2k + 3, \quad C := (k + 1)(k + 2), \quad P := \frac{k(1 - k)(k + 2)}{k + 1}, \quad g := \frac{P}{\sqrt{m}},\]
\[D := \frac{2(k + 3)^2(m - 1)}{m(m + 2)}, \quad a := P - \frac{P}{m}, \quad U := \frac{P}{m} - C t, \quad L := U - D,\]
and let $R(z)$ denote the larger characteristic root
\[R(z) := \frac{P + z + \sqrt{(P - z)^2 + 4 g^2}}{2},\]
so that $R(L)$ is the larger eigenvalue of the lower $2 \times 2$ comparison matrix and $R(U)$ is the larger eigenvalue of the upper $2 \times 2$ comparison matrix. Then for every $t \ge 0$ and every $0 < k < 1$,
\[P < R(L) \le r(t) \le R(U) \le P\left(1 + \frac{1}{m}\right),\]
with equality $R(U) = P(1 + 1/m)$ at $t = 0$ and strict inequalities $P < R(L) \le r(t) \le R(U) < P(1 + 1/m)$ for all $t > 0$.
\item \textbf{Exact $1/t$ coefficient and explicit $O(t^{-2})$ remainder band.} For every $t > 0$ and $0 < k < 1$,
\[-\frac{g^2\bigl(a + D + g^2/(Ct)\bigr)}{(Ct)^2} \le r(t) - \left(P + \frac{g^2}{Ct}\right) \le 0,\]
and in particular $r(t) = P + \frac{P^2}{m C t} + O_k(t^{-2})$ as $t \to \infty$. (For $t \ge 0$, $r(t) < R(U)$ also holds strictly: since a unit maximizer $(x, v)$ exists by Lemma~\ref{lem.unique}(3), equality would force $|A|^2 + |B|^2 = 1$, hence $x = A f$ and $v = B w$; since $R(U) > P$, we have $B \neq 0$, giving $h_\perp = B e_\perp$ and discarded loss $\langle h_\perp, (-Q_\perp) h_\perp \rangle_X \ge (1 - \mu_1)|B|^2 D > 0$.)
\end{enumerate}
\end{theorem}
```

<!-- statement
id: thm-main
label: PROVED
certificate: [results/derive_spitzer_identities.txt, results/results_spitzer_cert.txt]
-->

Figure 1 illustrates the matched two-sided enclosure $R(L) \le r(t) \le R(U)$ at $k = 0.50$ and the rescaled asymptotic convergence $t[r(t) - P] \to g^2/C = P^2/(mC)$ together with its certified nonasymptotic $O(t^{-1})$ band in rescaled $t$-units across representative wavenumbers.

![Matched two-sided magnetic growth-rate enclosure and asymptotic convergence for the magnetized Spitzer isothermal slab. Panel (a) shows the Gauss-Jacobi ($M=35$) squared growth rate $r(t)$ at $k = 0.50$ (solid black curve) enclosed between the lower bound $R(L)$ (dotted blue) and upper bound $R(U)$ (dashed teal), bounded below by the strong-field plateau $P = 5/12$ (dash-dotted amber) and above by the hydrodynamic ceiling $P(1+1/m) = 25/48$ (dotted slate), with the $t=0$ value $r(0) \approx 0.4431$ marked on the left margin. Panel (b) plots the rescaled shift $t\,[r(t) - P]$ for $k \in \{0.20, 0.50, 0.75\}$ converging monotonically to the exact leading coefficient $g^2/C = P^2/(mC)$ (horizontal dashed lines) inside the certified nonasymptotic band (shaded regions, height $O(t^{-1})$ in rescaled units).](figures/fig1_spitzer_enclosure.pdf)

<!-- audio-description
Two-panel scientific figure. Panel (a) plots squared growth rate r(t) from 0.405 to 0.530 on a logarithmic horizontal axis t = B_0^2 from 10^-2 to 10^3 at k = 0.50: the solid black Gauss-Jacobi curve starts near 0.443 and decays smoothly inside a teal shaded band bounded above by the dashed curve R(U) (approaching 0.5208 at small t) and below by the dotted curve R(L) (near 0.4295 at small t), pinching onto the amber plateau line P = 0.4167 at large t. Panel (b) plots t*(r(t)-P) from 0 to 0.014 against log t for k = 0.20 (blue, asymptote 0.00959), k = 0.50 (teal, asymptote 0.01157), and k = 0.75 (brown, asymptote 0.00401), each climbing inside its shaded band toward its horizontal dashed limit.
-->

A literature search conducted on 30 December 2026 across OpenAlex, Crossref, GitHub, Hexagon, and the live Lean Zulip streams (while the automated arXiv and Zenodo API queries timed out and Google Scholar, MathSciNet, and zbMATH were not separately queried; supplemented by direct inspection of the cited astrophysics texts) found no prior theorem establishing the matched two-mode finite-field enclosure $R(L) \le r(t) \le R(U)$ or the explicit $O(t^{-2})$ remainder band for the magnetized Spitzer isothermal slab.

# Physical Equations and Variational Reduction {#sec.variational}

In dimensionless isothermal magnetohydrodynamics ($c_s = 1$, $4\pi G = 2$, unit magnetic permeability) with equilibrium $\rho_0(y) = p_0(y) = \mathrm{sech}^2 y$ and $\mathbf{B}_0 = B_0 \hat{x}$, consider parallel perturbations with Lagrangian fluid displacement $\boldsymbol{\xi}(x, y, \tau) = (\xi_x(y), \xi_y(y), \xi_z(y)) e^{i k x + s \tau}$ ($k > 0$), Eulerian density perturbation $\delta\rho$, isothermal pressure perturbation $\delta p = \delta\rho$, gravitational potential perturbation $\delta\Phi$ decaying at infinity ($\delta\Phi \in H^1(\mathbb{R}, dy)$), and frozen-in magnetic perturbation $\delta\mathbf{B}$. Because $\mathbf{B}_0 = B_0 \hat{x}$ is uniform and parallel to the wavevector, the transverse displacement $\xi_z$ decouples completely and satisfies $\rho_0 s^2 \xi_z = -t k^2 \xi_z$, which admits only non-growing Alfvén oscillations ($s^2 \le 0$; neutral at $t = 0$). For the coupled planar components $(\xi_x, \xi_y)$, the linearized system is
\begin{align}
\delta\rho &= -i k \rho_0 \xi_x - (\rho_0 \xi_y)', \label{eq.cont} \\
(\partial_y^2 - k^2)\delta\Phi &= 2\delta\rho, \label{eq.poisson} \\
\delta\mathbf{B} &= \nabla \times (\boldsymbol{\xi} \times \mathbf{B}_0) = \bigl(-(B_0 \xi_y)',\; i k B_0 \xi_y,\; 0\bigr), \label{eq.ind} \\
\rho_0 s^2 \xi_x &= -i k \delta\rho - i k \rho_0 \delta\Phi, \label{eq.xmom} \\
\rho_0 s^2 \xi_y &= -\delta\rho' - \delta\rho\,\Phi_0' - \rho_0 \delta\Phi' + B_0^2 (\xi_y'' - k^2 \xi_y), \label{eq.ymom}
\end{align}
where primes denote $\frac{d}{dy}$ and the linearized Lorentz force $(\nabla \times \delta\mathbf{B}) \times \mathbf{B}_0$ has zero $x$-component and $y$-component $B_0^2(\xi_y'' - k^2 \xi_y)$. Using hydrostatic balance $\Phi_0' = -\rho_0'/\rho_0 = 2\tanh y$, define the normalized enthalpy-potential perturbation $W := \delta\rho/\rho_0 + \delta\Phi$. Expanding $-\rho_0 W'$ gives $-\delta\rho' + (\rho_0'/\rho_0)\delta\rho - \rho_0\delta\Phi' = -\delta\rho' - \delta\rho\,\Phi_0' - \rho_0\delta\Phi'$, matching the nonmagnetic part of \eqref{eq.ymom} identically.

Now rotate the horizontal phase by setting $x := -i \xi_x$ (so $\xi_x = i x$) and $v := \xi_y$, and put $r := s^2$ and $t := B_0^2 \ge 0$. Define the weighted Hilbert space $X := L^2(\mathbb{R}, \rho_0(y)\,dy)$ with inner product $\langle \phi, \psi \rangle_X := \int_{\mathbb{R}} \overline{\phi(y)}\,\psi(y)\,\rho_0(y)\,dy$ and norm $\|\cdot\|_X$. Define the differential operator
$$E v := -\frac{(\rho_0 v)'}{\rho_0} = -v' + 2\tanh(y)\,v$$
initially on $C_c^\infty(\mathbb{R}) \subset X$, and let $E$ denote its closure in $X$. Multiplication by $\mathrm{sech}\,y$ unitarily maps $X$ onto $L^2(\mathbb{R}, dy)$ and conjugates $E$ to $-\partial_y + \tanh y$ on $H^1(\mathbb{R}, dy)$, so $\mathrm{dom}(E) = \{v \in X : \mathrm{sech}(y)\,v \in H^1(\mathbb{R}, dy)\} = \{v \in X : v' \in X\}$. In particular, if $v \in H^1(\mathbb{R}, dy)$, then $\|v\|_X \le \|v\|_{L^2(dy)}$ (since $\rho_0 \le 1$) and $\|E v\|_X \le \|v'\|_{L^2(dy)} + 2\|v\|_{L^2(dy)} < \infty$, so $H^1(\mathbb{R}, dy) \subset \mathrm{dom}(E)$ continuously. Integrating by parts against $\psi \in C_c^\infty(\mathbb{R})$ gives
$$\langle \psi, E v \rangle_X = -\int_{\mathbb{R}} \overline{\psi}\,(\rho_0 v)'\,dy = \int_{\mathbb{R}} \overline{\psi'}\,v\,\rho_0\,dy = \langle E^* \psi, v \rangle_X, \qquad E^* \psi = \psi'.$$

With $h := \delta\rho/\rho_0 = k x + E v$, let $H := -\partial_y^2 + k^2$ on $L^2(\mathbb{R}, dy)$ (positive definite for $k > 0$ with form domain $H^1(\mathbb{R}, dy)$ and nonnegative quadratic magnetic form $b(v) := \|v'\|_{L^2(dy)}^2 + k^2\|v\|_{L^2(dy)}^2$), and set $K := 2 H^{-1}\rho_0$ and $Q := K - I$ on $X$. Because Poisson's equation \eqref{eq.poisson} with decaying boundary conditions reads $-H\delta\Phi = 2\rho_0 h$, we have $\delta\Phi = -K h$ and $W = h + \delta\Phi = (I - K) h = -Q h$. Equations \eqref{eq.xmom} and \eqref{eq.ymom} therefore become the coupled symmetric eigenvalue system
$$r x = -k W = k Q h, \qquad \rho_0 r v = -\rho_0 W' - t H v = \rho_0 (Q h)' - t H v.$$
Pairing the vertical equation weakly against $\bar{v}\,dy$ before absorbing $\rho_0$ into $X$ (and using $\langle v, \rho_0 (Q h)' \rangle_{L^2} = \langle v, E^* Q h \rangle_X = \langle E v, Q h \rangle_X$) yields $r(\|x\|_X^2 + \|v\|_X^2) = \mathcal{J}_t(x, v)$, where the quadratic growth form on $\mathcal{D}_t$ ($\mathcal{D}_0 := X \times \mathrm{dom}(E)$, and $\mathcal{D}_t := X \times H^1(\mathbb{R}, dy)$ for $t > 0$) is
$$\mathcal{J}_t(x, v) := \langle h, Q h \rangle_X - t\,b(v), \qquad h = k x + E v,$$
with the $t\,b(v)$ term omitted at $t = 0$. Since $\mathcal{A}_t$ is self-adjoint, eigenvalues $r = s^2$ are real and each simple positive $r > 0$ gives one growing mode $s = +\sqrt{r}$ (and one decaying partner $-\sqrt{r}$).

```{=latex}
\begin{lemma}[Hilbert-Schmidt compactness, Birman-Schwinger index, and rank-one positivity]\label{lem.bs}
For every $k > 0$:
\begin{enumerate}[label=(\arabic*)]
\item The operator $K = 2 H^{-1}\rho_0$ is bounded, positive, self-adjoint, and Hilbert-Schmidt (hence compact) on $X = L^2(\mathbb{R}, \rho_0\,dy)$, and $Q = K - I$ satisfies $Q \ge -I$.
\item Setting $L_1 := \partial_y + \tanh y$ and $L_1^* = -\partial_y + \tanh y$ on $L^2(\mathbb{R}, dy)$, we have the exact supersymmetric factorization
\[H - 2\rho_0 = L_1^* L_1 + (k^2 - 1), \qquad L_1 L_1^* = -\partial_y^2 + 1.\]
Hence $\sigma(H - 2\rho_0) = \{k^2 - 1\} \cup [k^2, \infty)$, so $H - 2\rho_0$ has exactly one negative eigenvalue for $0 < k < 1$ and none for $k \ge 1$.
\item Set $S := \sqrt{2}\,\rho_0^{1/2} H^{-1/2} : L^2(\mathbb{R}, dy) \to L^2(\mathbb{R}, dy)$, so that $U K U^{-1} = S S^*$ and the Schrödinger form in $H^{1/2}\psi$ equals $I - S^* S$. By Birman-Schwinger spectral equivalence, the number of eigenvalues of $K$ strictly exceeding $1$ (counting multiplicity) equals the negative Morse index of $H - 2\rho_0$. Specifically, $K$ is diagonalized in $X$ by the orthonormal Jacobi basis $\phi_n(\tau) = c_{n,k}(1-\tau^2)^{k/2} P_n^{(k,k)}(\tau)$ ($\tau = \tanh y$, $n \ge 0$), with $H\phi_n = (n+k)(n+k+1)\rho_0\phi_n$ and eigenvalues $\mu_n = \frac{2}{(n+k)(n+k+1)}$. For $0 < k < 1$, $\mu_0 = \frac{2}{k(k+1)} > 1$ is simple with normalized ground eigenfunction
\[f(y) = c_k \mathrm{sech}^k y, \qquad c_k := \left(\int_{\mathbb{R}} \mathrm{sech}^{2k+2} y\,dy\right)^{-1/2}, \qquad \|f\|_X = 1,\]
satisfying $H f = k(k+1)\rho_0 f$ and $Q f = \frac{P}{k^2} f$ where $P = \frac{k(1-k)(k+2)}{k+1} > 0$, while on $f^\perp \subset X$ every eigenvalue satisfies $\mu_n \le \mu_1 = \frac{2}{(k+1)(k+2)} < 1$, so $Q \le -\bigl(1 - \frac{2}{(k+1)(k+2)}\bigr) I_{f^\perp} < 0$. For $k \ge 1$, $\mu_0 \le 1$ so $Q \le 0$ everywhere on $X$.
\end{enumerate}
\end{lemma}
```

<!-- statement
id: lem-bs
label: PROVED
certificate: [results/derive_spitzer_identities.txt]
-->

```{=latex}
\begin{proof}
Under the unitary map $U : X \to L^2(\mathbb{R}, dy)$ given by $(U\psi)(y) := \rho_0(y)^{1/2}\psi(y) = \mathrm{sech}(y)\psi(y)$, $K$ conjugates to $\tilde{K} = U K U^{-1} = 2\rho_0^{1/2} H^{-1}\rho_0^{1/2} = S S^*$ on $L^2(\mathbb{R}, dy)$. Since $(-\partial_y^2 + k^2)^{-1}$ has integral kernel $\frac{1}{2k} e^{-k|y-y'|}$, $\tilde{K}$ has symmetric positive kernel $\tilde{K}(y, y') = \frac{1}{k}\mathrm{sech}(y) e^{-k|y-y'|}\mathrm{sech}(y')$ satisfying
\[\iint_{\mathbb{R}^2} |\tilde{K}(y, y')|^2\,dy\,dy' \le \frac{1}{k^2}\left(\int_{\mathbb{R}} \mathrm{sech}^2 y\,dy\right)^2 = \frac{4}{k^2} < \infty.\]
Thus $\tilde{K}$ (and hence $K$) is Hilbert-Schmidt, positive, and self-adjoint on $X$, so $Q = K - I \ge -I$.

For (2), direct differentiation gives $L_1^* L_1 = -\partial_y^2 + \tanh^2 y - \mathrm{sech}^2 y = -\partial_y^2 + 1 - 2\mathrm{sech}^2 y$ and $L_1 L_1^* = -\partial_y^2 + 1$. Since $L_1 \psi = 0 \iff \psi \propto \mathrm{sech}\,y \in L^2(\mathbb{R})$, $0$ is a simple eigenvalue of $L_1^* L_1$, while $\sigma(L_1^* L_1)\setminus\{0\} = \sigma(L_1 L_1^*)\setminus\{0\} = [1, \infty)$. Adding $k^2 - 1$ gives $\sigma(H - 2\rho_0) = \{k^2 - 1\} \cup [k^2, \infty)$.

For (3), $S S^*$ and $S^* S$ share identical nonzero spectrum with multiplicity, and in form notation for $\psi \in H^1(\mathbb{R}, dy)$, $\langle \psi, H\psi \rangle_{L^2} - 2\langle \psi, \rho_0\psi \rangle_{L^2} = \langle H^{1/2}\psi, (I - S^* S) H^{1/2}\psi \rangle_{L^2}$, establishing the exact Birman-Schwinger index identity. Under $\tau = \tanh y \in (-1, 1)$ ($d\tau = \rho_0\,dy$), writing $\phi(y) = (1-\tau^2)^{k/2} q(\tau)$ gives, via the integration-by-parts identity verified in \texttt{code/derive\_spitzer\_identities.py},
\[b(\phi) = \int_{-1}^1 (1-\tau^2)^k \bigl[(1-\tau^2) |q'(\tau)|^2 + k(k+1) |q(\tau)|^2\bigr]\,d\tau.\]
Because the Gegenbauer-Jacobi polynomials $P_n^{(k,k)}(\tau)$ are complete in the weighted space $L^2((-1,1), (1-\tau^2)^k\,d\tau)$ and satisfy the Sturm-Liouville equation $-\bigl[(1-\tau^2)^{k+1} P_n'\bigr]' = n(n+2k+1)(1-\tau^2)^k P_n$, the functions $\phi_n = c_{n,k}(1-\tau^2)^{k/2} P_n^{(k,k)}(\tau)$ form a complete orthonormal basis of $X$ satisfying $H\phi_n = [(n+k)(n+k+1)]\rho_0\phi_n$, hence $K\phi_n = \frac{2}{(n+k)(n+k+1)}\phi_n$. For $n=0$, $\phi_0 = f$ has $\mu_0 = \frac{2}{k(k+1)}$ and $Q f = (\mu_0 - 1)f = \frac{P}{k^2} f$; for $n \ge 1$ and any $k > 0$, $(n+k)(n+k+1) \ge (k+1)(k+2) > 2$, so $\mu_n \le \mu_1 = \frac{2}{(k+1)(k+2)} < 1$, proving $Q \le -(1-\mu_1) I_{f^\perp} < 0$. At $k \ge 1$, $\mu_0 \le 1$, so $Q \le 0$ on all of $X$.
\end{proof}
```

We now establish closedness, rank-one spectral isolation, and uniqueness of the unstable mode for all $k > 0$ using a decomposition valid on both $0 < k < 1$ and $k \ge 1$.

```{=latex}
\begin{lemma}[Closed energy form, spectral isolation, and rank-one instability uniqueness]\label{lem.unique}
For every $k > 0$ and $t \ge 0$, define the energy form $\mathcal{E}_t(u) := -\mathcal{J}_t(u)$ on $\mathcal{D}_t \subset X \times X$ ($u = (x, v)$). Let $h_\perp := h - \langle f, h \rangle_X f \in f^\perp$, let $Q_\perp$ denote the restriction of $Q$ to $f^\perp$ (with $Q_\perp \le 0$), and define the bounded functional $\Phi : X \times X \to \mathbb{C}$ of rank at most one (vanishing for $k \ge 1$) on the entire ambient space by
\[\Phi(x, v) := \sqrt{\max(P, 0)}\left(\langle f, x \rangle_X + \frac{1}{k}\langle f', v \rangle_X\right),\]
which agrees with $\frac{\sqrt{\max(P,0)}}{k}\langle f, k x + E v \rangle_X$ on $\mathcal{D}_0$. Set
\[\mathcal{N}_t(x, v) := \langle h_\perp, (-Q_\perp) h_\perp \rangle_X + \frac{\max(-P, 0)}{k^2}|\langle f, h \rangle_X|^2 + t\,b(v) \ge 0,\]
with the $t\,b(v)$ term omitted at $t = 0$. Then:
\begin{enumerate}[label=(\arabic*)]
\item $\mathcal{E}_t(x, v) = \mathcal{N}_t(x, v) - |\Phi(x, v)|^2$ on $\mathcal{D}_t$, where $\mathcal{N}_t$ is a closed nonnegative quadratic form on $\mathcal{D}_t$, so $\mathcal{E}_t$ is closed and bounded below on $X \times X$, defining a unique self-adjoint operator $A_t = -\mathcal{A}_t$.
\item If $k \ge 1$, then $P \le 0$, $\Phi \equiv 0$, and $\mathcal{E}_t = \mathcal{N}_t \ge 0$ everywhere on $\mathcal{D}_t$, so $A_t \ge 0$ has no negative eigenvalues ($N_{\mathrm{unst}} = 0$, with $r(t) = 0$ at $k = 1$).
\item If $0 < k < 1$, then $\mu_1(A_t) = -r(t) \le -P < 0$ while the second min-max level satisfies $\mu_2(A_t) \ge 0$. Hence $-r(t)$ is an isolated simple negative eigenvalue of $A_t$ strictly below $\sigma_{\mathrm{ess}}(A_t)$, and no two-dimensional complex subspace of $\mathcal{D}_t$ can have $\mathcal{J}_t > 0$ ($N_{\mathrm{unst}} = 1$, a unique growing complex eigenline).
\end{enumerate}
\end{lemma}
```

<!-- statement
id: lem-unique
label: PROVED
-->

```{=latex}
\begin{proof}
Since $f'(y) = -k c_k \mathrm{sech}^k(y)\tanh y$ lies in $X$, $\Phi$ is bounded on $X \times X$, and for $(x, v) \in \mathcal{D}_0$, $\langle f, E v \rangle_X = \langle E^* f, v \rangle_X = \langle f', v \rangle_X$ gives $\Phi(x, v) = \frac{\sqrt{\max(P,0)}}{k}\langle f, h \rangle_X$. Decomposing $h = \langle f, h\rangle_X f + h_\perp$ and using $Q f = (P/k^2) f$ yields
\begin{align*}
-\langle h, Q h \rangle_X
&= \langle h_\perp, (-Q_\perp) h_\perp \rangle_X - \frac{P}{k^2}|\langle f, h\rangle_X|^2 \\
&= \langle h_\perp, (-Q_\perp) h_\perp \rangle_X + \frac{\max(-P,0)}{k^2}|\langle f, h\rangle_X|^2 - \frac{\max(P,0)}{k^2}|\langle f, h\rangle_X|^2,
\end{align*}
so $\mathcal{E}_t = \mathcal{N}_t - |\Phi|^2$ identically on $\mathcal{D}_t$ for every $k > 0$. To verify that $\mathcal{N}_t$ is closed on $\mathcal{D}_t$, note that $h = k x + E v$ is closed as a map $\mathcal{D}_0 \to X$: if $(x_n, v_n) \to (x, v)$ in $X \times X$ and $h_n = k x_n + E v_n \to h$ in $X$, then $E v_n = h_n - k x_n \to h - k x$ in $X$, so closedness of $E$ gives $v \in \mathrm{dom}(E)$ and $E v = h - k x$. Because $-Q_\perp \ge c_1 I_{f^\perp}$ with $c_1 = 1 - \frac{2}{(k+1)(k+2)} > 0$ and $|\langle f, h\rangle_X| \le k\|x\|_X + \|f'\|_X\|v\|_X$, applying this bound to differences shows that convergence in $\mathcal{N}_t + \|\cdot\|_{X\times X}^2$ forces convergence of $h_\perp$ and $\langle f, h\rangle_X$, hence of $h$ in $X$ (so $E v = h - k x$ closes $v$ in $\mathrm{dom}(E)$ at $t = 0$, while $t b(v)$ directly controls $v$ in $H^1(\mathbb{R})$ when $t > 0$). Thus $\mathcal{N}_t$ is closed and nonnegative on $\mathcal{D}_t$, and subtracting the bounded rank-one term $|\Phi|^2$ preserves closedness and lower semiboundedness, defining $A_t$ via Kato's First Representation Theorem.

For $k \ge 1$, $\mathcal{E}_t = \mathcal{N}_t \ge 0$ everywhere, so $A_t \ge 0$; at $k = 1$, testing $(x, v) = (f, 0)$ gives $\mathcal{E}_t(f, 0) = 0$, so $r(t) = 0$. For $0 < k < 1$, testing $(x, v) = (f, 0) \in \mathcal{D}_t$ gives $h = k f$, $Q h = \frac{P}{k} f$, and $\mathcal{E}_t(f, 0) = -P < 0$, so $\mu_1(A_t) = -r(t) \le -P < 0$. Applying the min-max principle to the complex codimension-one hyperplane $\ker_{\mathbb{C}}\Phi \cap \mathcal{D}_t$,
\[\mu_2(A_t) = \sup_{\dim_{\mathbb{C}} W = 1} \inf_{\substack{u \in \mathcal{D}_t \cap W^\perp \\ \|u\| = 1}} \mathcal{E}_t(u) \ge \inf_{\substack{u \in \mathcal{D}_t \cap \ker_{\mathbb{C}}\Phi \\ \|u\| = 1}} \mathcal{N}_t(u) \ge 0.\]
Because $\mu_1(A_t) < 0 \le \mu_2(A_t) \le \inf \sigma_{\mathrm{ess}}(A_t)$, $-r(t)$ is an isolated simple eigenvalue of $A_t$ with no other negative spectrum, so no two-dimensional complex subspace can sustain $\mathcal{J}_t > 0$. On the real Hilbert subspace of real-valued rotated displacements $(x, v)$ with real-valued $\Phi$, the real codimension-one obstruction is formalized in \texttt{SpitzerSlab.one\_direction} (\texttt{lean/Challenge.lean}): if real-linearly independent $u_1, u_2$ satisfy $\mathcal{J}_t > 0$ on $\mathrm{span}_{\mathbb{R}}(u_1, u_2)\setminus\{0\}$, then either $\Phi(u_1) = 0$ (contradicting $\mathcal{J}_t(u_1) \le 0$) or $(\Phi u_2) u_1 - (\Phi u_1) u_2 \neq 0$ lies in $\ker_{\mathbb{R}}\Phi$ (also contradicting $\mathcal{J}_t \le 0$).
\end{proof}
```

# Matched Two-Mode Subspace Enclosure and Remainder Law {#sec.enclosure}

The key to enclosing $r(t)$ from both above and below across all $t \ge 0$ is that the vertical derivative mode $w := f'/\|f'\|_X$ is simultaneously an exact eigenfunction of $H$ weighted by $\rho_0$ and orthogonal to $f$ in $X$.

```{=latex}
\begin{lemma}[Magnetic eigenpartner $w$, Jacobi moment identities, and $2 \times 2$ reduction]\label{lem.two_mode}
Let $0 < k < 1$ and define $m := 2k + 3$, $C := (k + 1)(k + 2)$, $P := \frac{k(1-k)(k+2)}{k+1}$, $g := P/\sqrt{m}$, $D := \frac{2(k+3)^2(m-1)}{m(m+2)}$, and
\[w(y) := -\sqrt{m}\,f(y)\tanh y = \frac{\sqrt{m}}{k}\,f'(y).\]
Then:
\begin{enumerate}[label=(\arabic*)]
\item $\|w\|_X = 1$, $\langle f, w \rangle_X = 0$, $H w = C \rho_0 w$, and the sesquilinear magnetic form $b(v, w) := \int_{\mathbb{R}}(\overline{v'}\,w' + k^2 \overline{v}\,w)\,dy = C \langle v, w \rangle_X$ for all $v \in H^1(\mathbb{R}, dy)$. Consequently $b(v) \ge C |\langle w, v \rangle_X|^2$ for all $v \in H^1(\mathbb{R}, dy)$, with orthogonality $v - \langle w, v \rangle_X w \perp w$ causing the cross term $b(v - \langle w, v \rangle_X w, w)$ to vanish.
\item Under the probability measure $d\mu_k(y) := \rho_0(y) f(y)^2\,dy$ on $\mathbb{R}$,
\[\mathbb{E}[\tanh^2 y] = \frac{1}{m}, \qquad \mathbb{E}[\tanh^4 y] = \frac{3}{m(m+2)}.\]
\item The action $E w = \sqrt{m}\,f(y)\bigl(1 - (k+3)\tanh^2 y\bigr)$ decomposes orthogonally in $X = \mathrm{span}(f) \oplus f^\perp$ as
\[\langle f, E w \rangle_X = \frac{k}{\sqrt{m}}, \qquad \|E w - \langle f, E w \rangle_X f\|_X^2 = D.\]
\end{enumerate}
\end{lemma}
```

<!-- statement
id: lem-twomode
label: PROVED
certificate: [results/derive_spitzer_identities.txt]
-->

```{=latex}
\begin{proof}
Changing variables to $\tau = \tanh y \in (-1, 1)$ gives $d\tau = \rho_0(y)\,dy$ and $d\mu_k = c_k^2 (1 - \tau^2)^k\,d\tau$. Integration by parts on $(-1, 1)$ (where boundary terms vanish since $k > 0$) yields
\begin{align*}
\frac{d}{d\tau}\bigl[\tau(1-\tau^2)^{k+1}\bigr] &= (1-\tau^2)^k - (2k+3)\tau^2(1-\tau^2)^k,\\
\frac{d}{d\tau}\bigl[\tau^3(1-\tau^2)^{k+1}\bigr] &= 3\tau^2(1-\tau^2)^k - (2k+5)\tau^4(1-\tau^2)^k,
\end{align*}
which give $\mathbb{E}[\tanh^2 y] = \frac{1}{m}$ and $\mathbb{E}[\tanh^4 y] = \frac{3}{m+2}\mathbb{E}[\tanh^2 y] = \frac{3}{m(m+2)}$, proving (2). Since $\|w\|_X^2 = m\mathbb{E}[\tanh^2 y] = 1$ and $f w$ is odd, $w$ is unit-norm and orthogonal to $f$ in $X$. Differentiating $w = -\sqrt{m}\,c_k \mathrm{sech}^k(y)\tanh y$ directly (verified in \texttt{code/derive\_spitzer\_identities.py}) yields the eigenproblem
\[-w'' + k^2 w = (k+1)(k+2)\mathrm{sech}^2(y)\,w = C \rho_0 w,\]
so integrating by parts yields $b(v, w) = \langle v, C \rho_0 w \rangle_{L^2} = C\langle v, w \rangle_X$ for all $v \in H^1(\mathbb{R})$, whence $b(v) = b(v - B w) + C |B|^2 \ge C |B|^2$ for every $v \in H^1(\mathbb{R})$ ($B = \langle w, v \rangle_X$), proving (1). Finally, since $f' = -k f\tanh y$ and $(\tanh y)' = 1 - \tanh^2 y$,
\[E w = -w' + 2\tanh(y)\,w = \sqrt{m}\,f\bigl(1 - (k+3)\tanh^2 y\bigr).\]
Taking inner products with $f$ under $d\mu_k$ yields
\begin{align*}
\langle f, E w \rangle_X &= \sqrt{m}\left(1 - \frac{k+3}{m}\right) = \frac{k}{\sqrt{m}}, \\
\|E w\|_X^2 - \langle f, E w \rangle_X^2
&= m\left(1 - \frac{2(k+3)}{m} + \frac{3(k+3)^2}{m(m+2)}\right) - \frac{k^2}{m} = \frac{2(k+3)^2(m-1)}{m(m+2)} = D,
\end{align*}
proving (3).
\end{proof}
```

Table 1 summarizes the exact symbolic physical-PDE, operator, eigenfunction, and moment identities verified with zero residual by SymPy in `code/derive_spitzer_identities.py`.

| Identity | Symbolic relation | Residual |
|---|---|:---:|
| Equilibrium | $\Phi_0'' = 2\rho_0$, $p_0' + \rho_0\Phi_0' = 0$ | $0$ |
| Continuity | $\delta\rho = \rho_0(k x + E v)$ | $0$ |
| Force balance | $-\delta\rho' - \delta\rho\,\Phi_0' - \rho_0\delta\Phi' = \rho_0(Q h)'$ | $0$ |
| Variational pairing (real) | $x\rho_0 k Q h + v\rho_0(Q h)' = (k x + E v)\rho_0 Q h + [v\rho_0 Q h]'$ | $0$ |
| Factorization | $H - 2\rho_0 = L_1^* L_1 + (k^2 - 1)$ | $0$ |
| Ground mode | $H f = k(k+1)\rho_0 f$, $Q f = (P/k^2) f$ | $0$ |
| Magnetic partner | $H w = (k+1)(k+2)\rho_0 w$, $w = \frac{\sqrt{m}}{k} f'$ | $0$ |
| Longitudinal image | $E w = \sqrt{m}\,f(1 - (k+3)\tanh^2 y)$ | $0$ |
| Jacobi moments | $\mathbb{E}[\tanh^2] = 1/m$, $\mathbb{E}[\tanh^4] = 3/(m(m+2))$ | $0$ |
| Discarded norm | $\|E w - \langle f, E w \rangle_X f\|_X^2 = \frac{2(k+3)^2(m-1)}{m(m+2)}$ | $0$ |
| Tail ODE | $-u'' + 2 u'\tanh y = [-z'' + z - 2\rho_0 z]\cosh y$ | $0$ |

: Summary of key analytical identities verified symbolically in `code/derive_spitzer_identities.py`.

We now assemble the proof of parts (2) and (3) of Theorem 1.1 (with part (1) completed in Section \ref{sec.slope}).

```{=latex}
\begin{proof}[Proof of Theorem~\ref{thm.main}(2) and (3)]
Fix $0 < k < 1$ and $t \ge 0$. For the upper bound $r(t) \le R(U)$, take any $(x, v) \in \mathcal{D}_t$ with $\|x\|_X^2 + \|v\|_X^2 = 1$, and set $A := \langle f, x \rangle_X$, $B := \langle w, v \rangle_X$, so $|A|^2 + |B|^2 \le 1$. By Lemma~\ref{lem.bs}(3), $Q \le \frac{P}{k^2}|f\rangle\langle f|_X$; when $t > 0$, Lemma~\ref{lem.two_mode}(1) gives $b(v) \ge C |B|^2$ (while at $t = 0$ the magnetic term is absent). Since $\langle f, h \rangle_X = k A + \frac{k}{\sqrt{m}} B$, we obtain
\begin{align*}
\mathcal{J}_t(x, v) &\le \frac{P}{k^2}\left|k A + \frac{k}{\sqrt{m}} B\right|^2 - C t |B|^2 \\
&\le P |A|^2 + 2 g |A| |B| + \left(\frac{P}{m} - C t\right) |B|^2 \\
&= P |A|^2 + 2 g |A| |B| + U |B|^2 \le R(U)\,(|A|^2 + |B|^2) \le R(U),
\end{align*}
where the penultimate inequality is the sharp $2 \times 2$ quadratic bound (\texttt{SpitzerSlab.compression} in \texttt{lean/Challenge.lean}) and $R(U) > P > 0$. Taking the supremum over $\|x\|_X^2 + \|v\|_X^2 = 1$ gives $r(t) \le R(U)$. Since $U = \frac{P}{m} - C t \le \frac{P}{m}$ (strict for $t > 0$), strict increase $2 R'(z) = 1 + (z - P)/\sqrt{(P-z)^2 + 4g^2} > 0$ (\texttt{SpitzerSlab.root\_mono} non-strictly) and the exact plateau evaluation (\texttt{SpitzerSlab.root\_plateau}) yield $R(U) \le R(P/m) = P(1 + 1/m)$, with strict inequality for $t > 0$.

For the lower bound $R(L) \le r(t)$, test the two-mode ansatz $(x, v) = (\alpha f, \beta w) \in \mathcal{D}_t$ with real $\alpha, \beta$ satisfying $\alpha^2 + \beta^2 = 1$. Setting $e_\perp := E w - \frac{k}{\sqrt{m}} f$ (with $\|e_\perp\|_X^2 = D$ by Lemma~\ref{lem.two_mode}(3)) and $h_\perp := \beta e_\perp$, then $h = k\alpha f + \beta E w$ decomposes orthogonally in $X$ as
\[h = \left(k\alpha + \frac{k}{\sqrt{m}}\beta\right) f + h_\perp, \qquad \|h_\perp\|_X^2 = \beta^2 D.\]
Using $Q f = \frac{P}{k^2} f$ and $Q \ge -I$ on $f^\perp$ (Lemma~\ref{lem.bs}(1)), together with $b(w) = C$, we get
\[\mathcal{J}_t(\alpha f, \beta w) \ge P \alpha^2 + 2 g \alpha \beta + \left(\frac{P}{m} - D - C t\right)\beta^2 = P \alpha^2 + 2 g \alpha \beta + L \beta^2.\]
Maximizing over $\alpha^2 + \beta^2 = 1$ (\texttt{SpitzerSlab.compression} attainment) gives $r(t) \ge R(L) > P$.

Finally, for $t > 0$, write $T := C t > 0$, so $U = P - a - T$ and $L = P - a - D - T$ with $a = P - P/m > 0$ and $D > 0$. Applying \texttt{SpitzerSlab.matched\_error} (\texttt{lean/Challenge.lean}) directly to $R(L) \le r(t) \le R(U)$ yields
\[0 < r(t) - P \le \frac{g^2}{Ct}, \qquad 0 \le \frac{g^2}{Ct} - (r(t) - P) \le \frac{g^2\bigl(a + D + g^2/(Ct)\bigr)}{(Ct)^2},\]
which proves (2) and (3).
\end{proof}
```

Figure 2 displays the dispersion curves $r(k, t)$ across $k \in (0, 1]$ illustrating the field-invariant cutoff $k_J(B_0) = 1$ alongside the log-log $O(t^{-2})$ decay of the remainder $|r(t) - (P + g^2/(Ct))|$ under its proved upper bound.

![Dispersion curves and $O(t^{-2})$ remainder scaling for the magnetized Spitzer slab. Panel (a) shows the Gauss-Jacobi ($M=35$) maximal squared growth rate $r(k, t)$ plotted across $k \in \lbrack 0.02, 0.995\rbrack$ for $t \in \{0, 0.5, 2.0, 10.0\}$ converging downward onto the strong-field plateau $P(k)$ (dashed black) below the hydrodynamic ceiling $P(1+1/m)$ (dotted slate), with the field-invariant Jeans cutoff point $(1, 0)$ marked. Panel (b) compares the Gauss-Jacobi ($M=35$) remainder $|r(t) - P - g^2/(Ct)|$ (solid) against the proved upper bound $g^2(a + D + g^2/(Ct))/(Ct)^2$ (dashed) on log-log axes across $t \in \lbrack 1, 316\rbrack$ for $k \in \{0.20, 0.50, 0.75\}$.](figures/fig2_dispersion_and_slope.pdf)

<!-- audio-description
Two-panel scientific figure. Panel (a) plots maximal squared growth rate r(k, t) from -0.02 to 0.56 against along-field wavenumber k from 0 to 1.06: four colored solid curves (t = 0 red, t = 0.5 orange, t = 2.0 teal, t = 10.0 blue) lie monotonically between the dotted gray upper bound P(1+1/m) and the dashed black plateau P(k), all vanishing at k_J = 1. Panel (b) is a log-log plot of remainder magnitude from 10^-8 to 2e-2 against t from 1 to 316 for k = 0.20 (blue), 0.50 (teal), and 0.75 (brown), showing parallel straight lines of slope -2 with each solid Gauss-Jacobi curve lying strictly below its corresponding dashed proved upper bound.
-->

Figure 2 confirms both structural predictions across the sampled wavenumbers: magnetic tension lowers $r(k, t)$ without moving the threshold $k_J = 1$, and the remainder follows clean $t^{-2}$ scaling inside the proved analytic cap.

# Magnetic Slope and Zero-Field Domain Regularity {#sec.slope}

To complete part (1) of Theorem 1.1, we prove that $r'(t) < 0$ for every $t > 0$ and that this strict decrease extends to a finite strictly negative right derivative $r'(0^+) < 0$ across the domain transition from $\mathcal{D}_t = X \times H^1(\mathbb{R})$ ($t > 0$) to $\mathcal{D}_0 = X \times \mathrm{dom}(E)$ ($t = 0$).

```{=latex}
\begin{lemma}[Strict magnetic slope for $t > 0$ and $H^1$-regularity at $t = 0$]\label{lem.slope}
Fix $0 < k < 1$.
\begin{enumerate}[label=(\arabic*)]
\item For every $t > 0$, let $u_t = (x_t, v_t) \in \mathcal{D}_t$ be a unit-norm eigenvector of $\mathcal{A}_t$ with eigenvalue $r(t) > P > 0$. Then $v_t \neq 0$, $t \mapsto r(t)$ is real-analytic on $(0, \infty)$, and $r'(t) = -b(v_t) < 0$.
\item At $t = 0$, the unit-norm maximizer $(x_0, v_0) \in X \times \mathrm{dom}(E)$ satisfies $v_0 \in H^1(\mathbb{R}, dy)$ and $v_0 \neq 0$. Specifically, setting $u := Q h_0$ ($h_0 = k x_0 + E v_0$) and $z(y) := \mathrm{sech}(y)\,u(y)$, the conjugate function $z$ satisfies $e^{|y|} z, e^{|y|} z', e^{|y|} z'' \in L^2(\mathbb{R}, dy)$, whence $u, u', u'' \in L^2(\mathbb{R}, dy)$ and $v_0 = u'/r_0 \in H^1(\mathbb{R}, dy)$.
\item Consequently, the right derivative at $t = 0$ exists and satisfies
\[r'(0^+) = -b(v_0) < 0.\]
\end{enumerate}
\end{lemma}
```

<!-- statement
id: lem-slope
label: PROVED
certificate: [results/derive_spitzer_identities.txt]
-->

```{=latex}
\begin{proof}
For (1), on $t \in (0, \infty)$, the family of closed forms $\mathcal{E}_t(x, v) = \mathcal{N}_0(x, v) - |\Phi(x, v)|^2 + t\,b(v)$ has fixed form domain $\mathcal{D}_1 = X \times H^1(\mathbb{R})$ with equivalent local form norms and is therefore a Kato Type-(a) analytic family of forms (yielding a Type-(B) family of self-adjoint operators $A_t$). Because $-r(t)$ is an isolated simple eigenvalue of $A_t$ by Lemma~\ref{lem.unique}(3), analytic perturbation theory gives real-analyticity of $r(t)$ and the Hellmann-Feynman formula $r'(t) = -b(v_t) \le 0$. If $v_t = 0$, then the $y$-momentum Euler-Lagrange equation $0 = \rho_0(Q h_t)'$ forces $(Q h_t)' = 0$, so $Q h_t = c$ is constant on $\mathbb{R}$; the $x$-momentum equation $r(t) x_t = k Q h_t = k c$ and $h_t = k x_t$ then yield $Q h_t = (r(t)/k^2) h_t$, so $h_t$ would be a constant eigenfunction of $Q$ with positive eigenvalue $r(t)/k^2 > 0$. By Lemma~\ref{lem.bs}(3), the sole positive eigenspace of $Q$ is spanned by $f(y) = c_k \mathrm{sech}^k y$, which is nonconstant for $k > 0$ (alternatively, $v_t = 0$ forces $r(t) = P$, contradicting $r(t) > P$ from Theorem~\ref{thm.main}(2)). Thus $v_t \neq 0$ and $b(v_t) > 0$, giving $r'(t) < 0$.

For (2), let $r_0 := r(0) > P > 0$. Varying $x \in X$ and $v \in \mathrm{dom}(E)$ in $\mathcal{J}_0(x, v) = r_0(\|x\|_X^2 + \|v\|_X^2)$ yields $k Q h_0 = r_0 x_0$ and $\langle E\delta v, Q h_0 \rangle_X = r_0 \langle \delta v, v_0 \rangle_X$ for all $\delta v \in C_c^\infty(\mathbb{R}) \subset \mathrm{dom}(E)$. In distributions, $(Q h_0)' = r_0 v_0$. Putting $u := Q h_0 = K h_0 - h_0$, we have $x_0 = \frac{k}{r_0} u$ and $v_0 = \frac{1}{r_0} u'$. Substituting into $h_0 = k x_0 + E v_0$ and multiplying by $r_0$ gives
\[-u'' + 2\tanh(y)\,u' + (r_0 + k^2) u = r_0 K h_0.\]
Since $h_0 \in X$, $\rho_0 h_0 \in L^2(\mathbb{R}, dy)$ and hence $K h_0 = 2 H^{-1}(\rho_0 h_0) \in H^2(\mathbb{R}, dy) \subset L^2(\mathbb{R}, dy)$. Moreover, $\mathrm{sech}(y) h_0 = \rho_0^{1/2} h_0 \in L^2(\mathbb{R}, dy)$, so $z := \mathrm{sech}(y) u = \mathrm{sech}(y)(K h_0 - h_0) \in L^2(\mathbb{R}, dy)$. Substituting $u = \cosh(y) z$ into the ODE (verified symbolically in \texttt{code/derive\_spitzer\_identities.py}) eliminates the first-derivative term identically:
\[-z'' + (1 + r_0 + k^2) z = 2\rho_0 z + r_0 \mathrm{sech}(y)\,K h_0 =: R(y).\]
Observe that $e^{|y|} \rho_0(y) = e^{|y|}\mathrm{sech}^2 y \le 4$ and $e^{|y|}\mathrm{sech}(y) \le 2$ uniformly on $\mathbb{R}$, while both $z$ and $K h_0$ lie in $L^2(\mathbb{R}, dy)$. Hence $e^{|y|} R \in L^2(\mathbb{R}, dy)$. Letting $\alpha := \sqrt{1 + r_0 + k^2} > 1$, the unique $L^2$ solution of $(-\partial_y^2 + \alpha^2) z = R$ is
\[z(y) = \frac{1}{2\alpha} \int_{\mathbb{R}} e^{-\alpha|y - s|} R(s)\,ds, \qquad z'(y) = -\frac{1}{2}\int_{\mathbb{R}} \mathrm{sgn}(y - s) e^{-\alpha|y - s|} R(s)\,ds.\]
By the triangle inequality $|y| \le |s| + |y - s|$,
\begin{align*}
e^{|y|}|z(y)| &\le \frac{1}{2\alpha}\int_{\mathbb{R}} e^{-(\alpha - 1)|y - s|}\bigl(e^{|s|}|R(s)|\bigr)\,ds,\\
e^{|y|}|z'(y)| &\le \frac{1}{2}\int_{\mathbb{R}} e^{-(\alpha - 1)|y - s|}\bigl(e^{|s|}|R(s)|\bigr)\,ds.
\end{align*}
Because $\alpha > 1$, $s \mapsto e^{-(\alpha - 1)|s|}$ lies in $L^1(\mathbb{R})$, so Young's convolution inequality ($L^1 * L^2 \to L^2$) gives $e^{|y|} z, e^{|y|} z' \in L^2(\mathbb{R})$, and from $z'' = \alpha^2 z - R$ we also have $e^{|y|} z'' \in L^2(\mathbb{R})$. Since $u = \cosh(y) z$, $u' = \sinh(y) z + \cosh(y) z'$, $u'' = \cosh(y) z + 2\sinh(y) z' + \cosh(y) z''$, and $\cosh(y), |\sinh(y)| \le e^{|y|}$, it follows that $u \in H^2(\mathbb{R}, dy)$ and hence $v_0 = u'/r_0 \in H^1(\mathbb{R}, dy)$. The same non-longitudinal argument as in (1) shows $v_0 \neq 0$.

For (3), because $u_0 = (x_0, v_0) \in \mathcal{D}_1$ is admissible for every $t > 0$, testing $\mathcal{J}_t$ with $u_0$ gives $r(t) \ge r_0 - t\,b(v_0)$, so
\[\frac{r(t) - r_0}{t} \ge -b(v_0) \qquad \forall\, t > 0.\]
Conversely, testing $\mathcal{J}_0$ with the unit-norm $t$-maximizers $u_t = (x_t, v_t)$ gives $r_0 \ge \mathcal{J}_0(u_t) = r(t) + t\,b(v_t)$, so
\[\frac{r(t) - r_0}{t} \le -b(v_t) \qquad \forall\, t > 0.\]
In particular, $b(v_t) \le b(v_0)$ is uniformly bounded as $t \to 0^+$. Selecting any sequence $t_n \to 0^+$ realizing $\liminf_{t \to 0^+} b(v_t)$, $(u_{t_n})$ is bounded in $X \times H^1(\mathbb{R})$ and after passing to a subsequence and rotating the global phase converges weakly in $X \times H^1(\mathbb{R})$ to some $\tilde{u} = (\tilde{x}, \tilde{v}) \in X \times H^1(\mathbb{R})$ with $\|\tilde{u}\|_{X\times X} \le 1$. Weak convergence gives $\Phi(u_{t_n}) \to \Phi(\tilde{u})$, while weak lower semicontinuity of $\mathcal{N}_0$ gives $\liminf_{n} \mathcal{N}_0(u_{t_n}) \ge \mathcal{N}_0(\tilde{u})$, so $\mathcal{J}_0(\tilde{u}) \ge \lim_{n} r(t_n) = r_0 > 0$. Since $\mathcal{J}_0(u) \le r_0 \|u\|^2$ and $r_0$ is a simple eigenvalue with unit eigenvector $u_0$ (Lemma~\ref{lem.unique}(3)), we must have $\|\tilde{u}\| = 1$ and $\tilde{u} = u_0$ (after phase alignment), hence $v_{t_n} \rightharpoonup v_0$ weakly in $H^1(\mathbb{R})$. By weak lower semicontinuity of the $H^1$ form $b$, $\liminf_{t\to 0^+} b(v_t) \ge b(v_0)$. Comparing against the lower difference-quotient bound proves
\[\lim_{t \to 0^+} \frac{r(t) - r_0}{t} = -b(v_0) < 0.\]
\end{proof}
```

Combining Lemmas \ref{lem.bs}, \ref{lem.unique}, and \ref{lem.slope} completes Theorem \ref{thm.main}(1) and hence the entire proof of Theorem \ref{thm.main}.

# Formal Verification and Numerical Certification {#sec.verification}

Theorem \ref{thm.main} is backed by three complementary machine-checked verification layers with well-defined scope boundaries:

1. **Lean 4 formalization (`lean/`):** The statement boundary `lean/Challenge.lean` (42 lines) and zero-`sorry` proof library `lean/SpitzerSlab/Theorems.lean` formalize the upper characteristic root `SpitzerSlab.root` together with `root_mono`, `root_plateau`, `compression` (sharp $2 \times 2$ quadratic bound and attainment), `one_direction` (real-linear codimension-one obstruction), and `matched_error` (nonasymptotic $O(t^{-1})$ and $O(t^{-2})$ remainder inequalities). All five theorems compile cleanly under Lean `4.36.0` + Mathlib `v4.36.0`, depend solely on the standard axioms `[propext, Classical.choice, Quot.sound]` (`results/lean_axioms_check.txt`), pass external kernel verification (`lake env leanchecker SpitzerSlab.Theorems`), and pass zero-trust signature auditing (`results/lean_challenge_check.json`). The PDE derivation, function-space domains, spectral isolation, and magnetic slope remain prose proofs rather than Lean theorems.
2. **Symbolic identities and Gauss-Jacobi / PDE cross-checks:** Using `code/derive_spitzer_identities.py` and `code/verify_spitzer_spectral.py`, SymPy checks 26 symbolic identities (linearized continuity, vertical gravitational force, variational pairing, Birman-Schwinger factorization, Jacobi eigenfunctions and moments, discarded norm $D$, root plateau, remainder shift, and $t=0$ conjugate tail ODE) to exact zero residual (`results/derive_spitzer_identities.txt`). Numerically, the $\rho_0$-weighted operators satisfy $H \phi_n = (n+k)(n+k+1)\rho_0 \phi_n$ and $K \phi_n = \frac{2}{(n+k)(n+k+1)}\phi_n$ in the orthonormal Jacobi basis $\phi_n(\tau) = c_{n,k}(1-\tau^2)^{k/2} P_n^{(k,k)}(\tau)$, while $E \phi_n$ maps degree $\le M-1$ into degree $\le M$ without truncation loss on $M+1$ output modes. Nested basis convergence ($M = 20, 35, 50$; largest $M=35 \to 50$ shift $8.84 \times 10^{-6}$ at $k=0.50, t=0$, and $\le 10^{-15}$ in the archived positive-$t$ sample at $t = 1, 100$ with extended-precision Rayleigh refinement), direct physical finite-difference solves on $[-8, 8]$ ($N = 240$, first unknown $u = i k \xi_x = -k x$ with $W = (I - 2 H^{-1}\rho_0) h$ discretized via $P_\phi \approx -H$ using one-sided outgoing Poisson Robin elimination $\delta\Phi'(\pm L) \pm k\,\delta\Phi(\pm L) = 0$, homogeneous Dirichlet conditions $v(\pm L) = 0$, centered derivatives with implicit zero extension of $W$, and count of real parts exceeding $10^{-6}$, relative discrepancy $\le 3.19 \times 10^{-4}$), cutoff stability at $k \ge 1$ (`sup_spec <= 10^{-12}` across all nine `k >= 1` checks, zero on the Rayleigh solver up to roundoff), forward-step negative slope checks at $t = 0$, and enclosure/remainder checks with extended-precision Rayleigh refinement across $k \in \{0.05, 0.10, 0.25, 0.50, 0.75, 0.90, 0.95\}$ and $t \in \{0, 0.01, 0.1, 1, 10, 100, 1000\}$ are archived in `results/verify_spitzer_spectral.txt`.
3. **Zero-libm C99 interval certifier (`code/spitzer_cert.c`, `code/replay.sh`):** Using explicit SSE/MXCSR upward rounding (`0x5F80u`: `RC = +inf`, exceptions masked, FTZ=0, DAZ=0), cancellation-free rationalized formulas $R(z) - P = 2g^2/(\Delta_z + \sqrt{\Delta_z^2 + 4g^2})$ ($\Delta_z = P - z$), bit-stepped Newton-Heron `iv_sqrt` without `libm`, exact `%a` binary64 hex output paired with strictly separated `strtod()`-verified outward decimals, strict upper-versus-lower endpoint comparisons (`dU.hi <= g2_over_T.lo` and `rem_L.hi <= rem_hi_bound.lo`), and strict compiler flags (`-std=c99 -Wall -Wextra -Werror -ffp-contract=off -frounding-math -fno-fast-math -mno-fma -mno-80387 -fno-builtin`, no `-lm`), the certifier certifies all 56 rational `(k, t)` grid points with zero FMA instructions, zero hardware `sqrt`, zero x87 instructions, zero `libm` symbols, and matching payload SHA-256 digests (`results/results_spitzer_cert.txt`, prefix `34933293dfc73ad0`) across `-O0`, `-O2`, and `UBSan` (plus `UBSan+ASan` on hosts without virtual-memory limits) on both GCC 15.2.0 (`results/audit_cert.txt`) and GCC 13.3.0 (`results/audit_cert_gcc13.txt`). Six paired control, sabotage, and regression tests verify exact rejection codes (`4, 4, 8, 3, 4`) for below-$P$, above-$R(U)$, dropped-$D$, sign-flipped-$U$, and wide-overlapping intervals plus strict outward rounding on binary64 `0.3` (`results/results_spitzer_cert.txt`).

Table 2 reports certified C99 intervals $[R(L), R(U)]$ and $O(t^{-2})$ remainder caps (outwardly rounded directly from `results/results_spitzer_cert.txt`) alongside Gauss-Jacobi ($M=35$) growth rates $r(t)$ across selected $(k, t)$ pairs.

| $k$ | $t$ | $R(L)$ (C99) | $r(t)$ ($M=35$) | $R(U)$ (C99) | $O(t^{-2})$ cap |
|---:|---:|---:|---:|---:|---:|
| $0.10$ | $0$ | $\ge 0.17528289$ | $0.17785608$ | $\le 0.22551137$ | $\text{N/A}$ |
| $0.10$ | $1$ | $\ge 0.17367400$ | $0.17409282$ | $\le 0.17561168$ | $4.60439 \times 10^{-3}$ |
| $0.10$ | $1000$ | $\ge 0.17182217$ | $0.17182217$ | $\le 0.17182218$ | $4.59750 \times 10^{-9}$ |
| $0.50$ | $0$ | $\ge 0.42947811$ | $0.44306435$ | $\le 0.52083334$ | $\text{N/A}$ |
| $0.50$ | $1$ | $\ge 0.42275308$ | $0.42437435$ | $\le 0.42732248$ | $1.04524 \times 10^{-2}$ |
| $0.50$ | $1000$ | $\ge 0.41667823$ | $0.41667823$ | $\le 0.41667824$ | $1.04168 \times 10^{-8}$ |
| $0.90$ | $0$ | $\ge 0.13844507$ | $0.14511503$ | $\le 0.16598685$ | $\text{N/A}$ |
| $0.90$ | $1$ | $\ge 0.13779756$ | $0.13801158$ | $\le 0.13806801$ | $4.72762 \times 10^{-4}$ |
| $0.90$ | $1000$ | $\ge 0.13736913$ | $0.13736913$ | $\le 0.13736914$ | $4.72670 \times 10^{-10}$ |

: Outward-rounded C99 interval bounds $R(L)$ and $R(U)$, Gauss-Jacobi ($M=35$) growth rates $r(t)$, and certified $O(t^{-2})$ remainder caps rounded upward directly from `results/results_spitzer_cert.txt` and `results/verify_spitzer_spectral.txt`.

Across all pairs in Table 2, the Gauss-Jacobi value $r(t)$ sits strictly inside the C99 enclosure $[R(L), R(U)]$, and the interval width $R(U) - R(L)$ contracts rapidly as $t$ grows from $0$ to $1000$.

# Concluding remarks {#sec.concluding}

We have established a complete variational, spectral, and nonasymptotic enclosure theory for linear Jeans instability of the magnetized Spitzer isothermal self-gravitating slab $\rho_0(y) = \mathrm{sech}^2 y$ under a uniform horizontal magnetic field $B_0 \hat{x}$. Rotating the horizontal phase separates the rank-one self-gravitating unstable channel from a closed nonnegative energy remainder, proving that the Jeans cutoff $k_J(B_0) = 1$ and the single unstable mode on $0 < k < 1$ persist for all $t = B_0^2 \ge 0$ while the maximal squared growth rate $r(t)$ decreases strictly with an $H^1$-admissible slope down to $t = 0^+$. Exploiting the exact $\rho_0$-weighted $H$-eigenbasis pair $(f, w)$ produces the closed-form two-sided enclosure $P < R(L) \le r(t) \le R(U) \le P(1 + 1/m)$ for all $t \ge 0$ and $0 < k < 1$ together with the explicit strong-field asymptotic remainder $r(t) = P + P^2/(m C t) + O_k(t^{-2})$.

Three scope boundaries define the limits of this result. First, the analysis governs linear ideal isothermal magnetohydrodynamic perturbations about the exact $\mathrm{sech}^2 y$ equilibrium with a uniform horizontal field $\mathbf{B}_0 = B_0 \hat{x}$; non-isothermal equations of state, oblique or vertical magnetic fields, nonuniform background fields, and nonlinear evolution are outside its scope. Second, the theorem treats parallel wavevectors $k > 0$ perpendicular to the slab stratification; two-dimensional oblique wavevectors $(k_x, k_z)$ with $k_z \neq 0$ involve cross-field Alfvén coupling not captured by the one-dimensional reduction here. Third, the Lean 4 formalization certifies the five core algebraic, matrix-compression, and asymptotic-remainder theorems (`SpitzerSlab.root_mono`, `root_plateau`, `compression`, `one_direction`, `matched_error`), while the infinite-dimensional Hilbert-space operator steps (compactness, supersymmetric factorization, and $t \to 0^+$ tail regularity) rest on the prose proofs verified symbolically and numerically.

# Code and data {#sec.code}

The code and data are archived at https://github.com/mik-tf/magnetized-spitzer-slab-jeans-enclosure (DOI: 10.5281/zenodo.25822575).

The repository includes the Lean 4 formalization (`lean/Challenge.lean`, `lean/SpitzerSlab/Theorems.lean`, `lean/AxiomsCheck.lean`), symbolic verification script (`code/derive_spitzer_identities.py`), Gauss-Jacobi and finite-difference spectral cross-check (`code/verify_spitzer_spectral.py`), zero-libm C99 interval certifier (`code/spitzer_cert.c`), replay script (`code/replay.sh`), figure scripts (`figures/make_figures.py`, `intro/figures/make_intro_figure.py`), and archived verification logs in `results/` with dual-compiler audits (`results/audit_cert.txt`, `results/audit_cert_gcc13.txt`) and SHA-256 checksums in `results/SHA256SUMS`.

To reproduce the C99 certification (`-O0 == -O2 == UBSan`, plus `UBSan+ASan` when unlimited, FMA=0, zero libm, and paired sabotage suite) and Python checks into `<out_dir>` (or updating `results/` when omitted):
```bash
bash code/replay.sh <out_dir>
RUN_PYTHON=1 bash code/replay.sh <out_dir>
```

# Acknowledgements {#sec.ack .unnumbered}

We are grateful to Lyman Spitzer, Jr., whose equilibrium model in *The Dynamics of the Interstellar Medium. III. Galactic Distribution* [Spi42], together with Tomoya Nagai, Shu-ichiro Inutsuka, and Shoken M. Miyama's magnetized slab stability analysis in *An Origin of Filamentary Structure in Molecular Clouds* [NIM98], is the starting point of the two-sided enclosure analysis here.

# Use of AI {#sec.ai .unnumbered}

ChatGPT (OpenAI), Gemini (Google) and Qwen (Alibaba) were used in December 2026, under the author's direction, for exploratory computation, derivations, Lean 4 formalization, C99 and Python checks, figures, literature search, refereeing and drafting.

# References {#sec.refs .unnumbered}

**[DKL21]** J.-B. Durrive, R. Keppens, and M. Langer, *An MHD spectral theory approach to Jeans' magnetized gravitational instability*, Mon. Not. R. Astron. Soc. **506** (2021), 2336-2361, doi:10.1093/mnras/stab1726.

**[EE78]** B. G. Elmegreen and D. M. Elmegreen, *Star formation in shock-compressed layers*, Astrophys. J. **220** (1978), 1051-1062, doi:10.1086/155991.

**[Led51]** P. Ledoux, *Sur la stabilité gravitationnelle d'une nébuleuse isotherme*, Ann. Astrophys. **14** (1951), 438-447.

**[LP93]** S. H. Lubow and J. E. Pringle, *The gravitational stability of a compressed slab of gas*, Mon. Not. R. Astron. Soc. **263** (1993), 701-706, doi:10.1093/mnras/263.3.701.

**[Nak88]** T. Nakano, *Gravitational Instability of Magnetized Gaseous Disks*, Publ. Astron. Soc. Japan **40** (1988), 593-604, doi:10.1093/pasj/40.5.593.

**[NIM98]** T. Nagai, S. Inutsuka, and S. M. Miyama, *An Origin of Filamentary Structure in Molecular Clouds*, Astrophys. J. **506** (1998), 306-322, doi:10.1086/306249.

**[Spi42]** L. Spitzer, Jr., *The Dynamics of the Interstellar Medium. III. Galactic Distribution*, Astrophys. J. **95** (1942), 329-344, doi:10.1086/144407.
