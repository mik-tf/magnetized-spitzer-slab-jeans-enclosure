---
title: "How a Magnetic Field Slows a Collapsing Gas Sheet Without Stopping It"
author: "Michaël Perreault"
description: "A plain-English introduction to rank-one Jeans instability uniqueness, two-sided magnetic growth-rate enclosure, and strong-field asymptotic decay for parallel linear modes in the magnetized Spitzer isothermal slab."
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
header_title: "How a magnetic field slows a collapsing gas sheet"
header-includes:
  - |
    ```{=latex}
    \usepackage{float}\floatplacement{figure}{H}
    ```
---

Michaël Perreault, ORCID 0009-0003-0017-7658, Independent researcher.

**Abstract.** A flat, self-gravitating layer of isothermal gas balanced by thermal pressure is linearly unstable to parallel perturbations whenever their wavelength exceeds a critical threshold. Adding a uniform horizontal magnetic field slows that linear growth down by resisting vertical bending, yet never shifts the critical cutoff wavenumber or eliminates the instability entirely. This plain-English companion explains the exact variational energy balance, the matched two-mode sandwich, and the strong-field asymptotic formula proved for parallel linear modes in the accompanying research paper *Magnetized Spitzer Isothermal Slab: Rank-One Instability Uniqueness, Matched Two-Sided Enclosure, and Exact 1/t Coefficient*.

**Keywords.** Spitzer isothermal slab, Jeans instability, magnetic tension, variational bound, asymptotic expansion, computer-assisted proof.

*Version 1.0.1, 2026-12-31. DOI: [10.5281/zenodo.25822575](https://doi.org/10.5281/zenodo.25822575). Preprint. CC BY 4.0.*

# Sliding along field lines, bending across them {#sec.intro}

In 1942, Lyman Spitzer, Jr. [Spi42] derived an exact bell-shaped equilibrium profile for an infinite, isothermal sheet of self-gravitating gas: $\rho_0(y) = \mathrm{sech}^2 y$. When perturbed along the sheet with parallel linear wavenumber $k > 0$, Ledoux [Led51] showed that short-wavelength perturbations ($k \ge 1$) have no exponentially growing modes (neutral at $k = 1$, and for $k > 1$ oscillatory, or neutral for $h = 0$ at $B_0 = 0$), whereas long-wavelength disturbances ($0 < k < 1$) grow exponentially in the linear regime.

What happens when a uniform magnetic field $\mathbf{B}_0 = B_0 \hat{x}$ runs horizontally through the gas layer? Because the unperturbed field is straight and uniform, it exerts no equilibrium force, so Spitzer's $\mathrm{sech}^2 y$ density profile remains unchanged. When the gas is perturbed, however, the two directions of motion behave completely differently:

- **Horizontal sliding ($x$-motion):** Gas can slide freely parallel to $\mathbf{B}_0$ without bending magnetic field lines, so magnetic tension imposes zero penalty on horizontal compression.
- **Vertical bending ($v$-motion):** Moving gas vertically bows the horizontal field lines upward and downward, incurring a magnetic restoring energy proportional to $t = B_0^2$.

This asymmetry explains why the instability cutoff stays at $k_J(B_0) = 1$ for every field strength (Nagai, Inutsuka, and Miyama [NIM98] noted this cancellation in the thick-layer limit, whereas their Section 3.2 notes boundary motion alters thin-layer cutoffs; we deduce $v = 0$ rigorously on $\mathbb{R}$): for $t > 0$, vertical bending at $s = 0$ costs magnetic energy, forcing $v = 0$.

![Magnetic suppression of linear gravitational growth rates and the two-mode enclosure in the magnetized Spitzer slab. Panel (a) shows squared growth rates $s^2$ versus wavenumber $k$ for increasing field strength $t = B_0^2 = 0, 1, 10$, illustrating that the field reduces the peak growth rate toward the pure longitudinal plateau $P(k)$ while leaving the Jeans cutoff $k_J = 1$ fixed. Panel (b) displays the exact two-mode enclosure $R(L) \le r(t) \le R(U)$ at $k = 0.50$ pinching onto the strong-field expansion $P + g^2/(Ct)$ as $t$ grows.](figures/fig1_spitzer_intro.pdf)

<!-- audio-description
Two-panel explanatory figure. Panel (a) plots squared growth rate s^2 from -0.01 to 0.50 against wavenumber k from 0 to 1.05 for B_0 = 0 (red), B_0^2 = 1 (teal), B_0^2 = 10 (blue), and the infinite-field plateau P(k) (dashed black), all crossing zero together at k_J = 1. Panel (b) plots r(t) on a log t axis at k = 0.50, showing the solid black eigenvalue lying inside the teal shaded sandwich [R(L), R(U)] and approaching the dashed amber asymptotic curve P + g^2/(Ct) above the dotted plateau P = 5/12.
-->

Figure 1 shows both features together: stronger horizontal fields push the growth curve downward toward a strictly positive limiting plateau $P(k) = \frac{k(1-k)(k+2)}{k+1}$, without ever closing the unstable window $(0, 1)$.

# Why only one unstable mode exists {#sec.rankone}

By rotating the phase of the horizontal displacement and weighting by the equilibrium density $\rho_0(y)$, the linearized equations collapse into maximizing the difference between a gravitational-thermal energy $\langle h, Q h \rangle_X$ and a magnetic bending energy $t\,b(v)$. Using the Birman-Schwinger principle and an exact supersymmetric factorization of the Schrödinger operator $-\partial_y^2 + k^2 - 2\mathrm{sech}^2 y$, the operator $Q$ turns out to have **at most one** positive eigendirection $f(y) \propto \mathrm{sech}^k y$.

Because $Q$ has only one unstable eigendirection, no two-dimensional subspace can sustain positive growth energy on every nonzero linear combination: any nontrivial pair admits a combination canceling its component along $f$ and falling into the nonpositive part of $Q$. Thus for every $0 < k < 1$ and $t \ge 0$, there is a unique growing complex eigenline with eigenvalue $r(t) = s^2 > 0$.

# Sandwiching the growth rate with two exact modes {#sec.sandwich}

To bound $r(t)$ tightly from both sides, we pair the positive density mode $f(y)$ with its vertical partner $w(y) \propto f'(y)$, which is an exact eigenfunction of the magnetic operator weighted by $\rho_0$ so remaining vertical shapes decouple cleanly:

- **Upper bound $R(U)$:** Dropping $Q_\perp$ outside $f$ leaves a $2 \times 2$ comparison matrix whose larger root $R(U)$ strictly bounds $r(t)$ from above for all $t \ge 0$ (equality forces $|A|^2+|B|^2=1$ and positive loss $(1-\mu_1)|B|^2 D > 0$).
- **Lower bound $R(L)$:** Evaluating the full energy on $\mathrm{span}((f, 0), (0, w))$ captures the exact coupling $g = P/\sqrt{2k+3}$ and loses only a single computable scalar $D$, yielding the lower $2 \times 2$ comparison root $R(L) \le r(t)$.

As $t = B_0^2 \to \infty$, vertical motion decays at rate $O(t^{-1})$ and both bounds pinch to $r(t) = P + P^2/(m C t) + O_k(t^{-2})$ with an explicit nonasymptotic error cap for every $t > 0$.

# Trusting the proof {#sec.trust}

Five core algebraic, compression, and remainder theorems are proved in Lean 4 against `leanchecker` and standard axioms only. Twenty-six identities pass to zero residual in SymPy, Gauss-Jacobi and finite-difference PDE checks confirm the bounds, and a zero-libm C99 certifier matches across `-O0`, `-O2`, and `UBSan` (plus `UBSan+ASan`) on GCC 15.2.0 and 13.3.0 with five sabotage rejections and one decimal regression.

# Acknowledgements {#sec.ack .unnumbered}

We are grateful to Lyman Spitzer, Jr., whose equilibrium model in *The Dynamics of the Interstellar Medium. III. Galactic Distribution* [Spi42], together with Tomoya Nagai, Shu-ichiro Inutsuka, and Shoken M. Miyama's magnetized slab stability analysis in *An Origin of Filamentary Structure in Molecular Clouds* [NIM98], led us to the two-sided enclosure framework on which the paper is built.

# Use of AI {#sec.ai .unnumbered}

ChatGPT (OpenAI), Gemini (Google) and Qwen (Alibaba) were used in December 2026, under the author's direction, for drafting, figures and checks.

# Read the research paper {#sec.read .unnumbered}

Full proofs appear in *Magnetized Spitzer Isothermal Slab: Rank-One Instability Uniqueness, Matched Two-Sided Enclosure, and Exact 1/t Coefficient*.

# References {#sec.refs .unnumbered}

**[DKL21]** J.-B. Durrive, R. Keppens, and M. Langer, *An MHD spectral theory approach to Jeans' magnetized gravitational instability*, Mon. Not. R. Astron. Soc. **506** (2021), 2336-2361, doi:10.1093/mnras/stab1726.

**[EE78]** B. G. Elmegreen and D. M. Elmegreen, *Star formation in shock-compressed layers*, Astrophys. J. **220** (1978), 1051-1062, doi:10.1086/155991.

**[Led51]** P. Ledoux, *Sur la stabilité gravitationnelle d'une nébuleuse isotherme*, Ann. Astrophys. **14** (1951), 438-447.

**[LP93]** S. H. Lubow and J. E. Pringle, *The gravitational stability of a compressed slab of gas*, Mon. Not. R. Astron. Soc. **263** (1993), 701-706, doi:10.1093/mnras/263.3.701.

**[Nak88]** T. Nakano, *Gravitational Instability of Magnetized Gaseous Disks*, Publ. Astron. Soc. Japan **40** (1988), 593-604, doi:10.1093/pasj/40.5.593.

**[NIM98]** T. Nagai, S. Inutsuka, and S. M. Miyama, *An Origin of Filamentary Structure in Molecular Clouds*, Astrophys. J. **506** (1998), 306-322, doi:10.1086/306249.

**[Spi42]** L. Spitzer, Jr., *The Dynamics of the Interstellar Medium. III. Galactic Distribution*, Astrophys. J. **95** (1942), 329-344, doi:10.1086/144407.
