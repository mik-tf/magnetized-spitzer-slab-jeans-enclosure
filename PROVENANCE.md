# Provenance

Paper: "Magnetized Spitzer Isothermal Slab: Rank-One Instability Uniqueness, Matched Two-Sided Enclosure, and Exact 1/t Coefficient", author Michaël Perreault. Dates are local time (UTC-5). Commits are those of the research repository.

Author model family: Gemini (Google)
Referee model family: ChatGPT (OpenAI)
Priority auditor model family: ChatGPT (OpenAI)

## Timeline

| Date | Step | Commit |
|---|---|---|
| 2026-12-30 | Symbolic SymPy verification of 26 zero-residual linearized PDE, variational pairing, Birman-Schwinger, Jacobi moment, root plateau, and conjugate tail identities (`code/derive_spitzer_identities.py`), Gauss-Jacobi trial truncations and direct physical finite-difference MHD cross-checks (`code/verify_spitzer_spectral.py`), and zero-libm C99 directed-rounding interval certifier (`code/spitzer_cert.c`, `code/replay.sh`, `-O0 == -O2 == UBSan`, plus `UBSan+ASan`, FMA=0, GCC 15.2.0 and GCC 13.3.0 matching payload SHA-256 digests `results/audit_cert.txt` and `results/audit_cert_gcc13.txt`, 6 paired sabotage/regression tests). | the commits that add this folder |
| 2026-12-30 | Lean 4 formalization (`lean/Challenge.lean`, `lean/SpitzerSlab/Theorems.lean`, `lean/AxiomsCheck.lean`) proving all five core algebraic, matrix-compression, and asymptotic-remainder theorems with zero `sorry` and standard axioms only, verified via `leanchecker` and `lean-challenge-check` (`results/lean_axioms_check.txt`, `results/leanchecker_check.txt`, `results/lean_challenge_check.json`). | the commits that add this folder |
| 2026-12-30 | Manuscript (`paper.md`), companion introduction (`intro/intro.md`), publication figures (`figures/`, `intro/figures/`), adversarial boundary-hypothesis scan (`results/boundary_scan.txt`), literature/news/Zulip/bibliography checks, Round 1 and Round 2 cross-family refereeing, and SHA-256 checksums (`results/SHA256SUMS`). | the commits that add this folder |

## Unformalized-Prose Lemma Inventory

| Lemma / Result | Status | Not in Lean/C99 | Checked by independent referee family |
|---|---|---|---|
| Section 2 PDE reduction ($x = -i\xi_x$, $h = \delta\rho/\rho_0 = kx + Ev$, $\delta\Phi = -Kh$, $W = -Qh$, $b(v)$) | new variational formulation of classical MHD equations | Infinite-dimensional PDE / Sobolev space derivation exceeds the finite-dimensional Lean 4 subset; linearized force and pairing checked symbolically in `code/derive_spitzer_identities.py` | ChatGPT (OpenAI) |
| Lemma 2.1 (Hilbert-Schmidt compactness, $S=\sqrt{2}\rho_0^{1/2}H^{-1/2}$ index transfer, and Jacobi eigenbasis of $K$) | new synthesis of classical Birman-Schwinger / Jacobi diagonalization | Infinite-dimensional Hilbert-space compactness and spectral diagonalization exceed the Lean 4 subset | ChatGPT (OpenAI) |
| Lemma 2.2 (Closed energy form $\mathcal{E}_t = \mathcal{N}_t - \lvert \Phi \rvert^2$ on all $k > 0$ and $\mu_1 < 0 \le \mu_2$ complex spectral isolation for $0 < k < 1$) | new | Unbounded closed quadratic forms on $X \times \mathrm{dom}(E)$ / $X \times H^1(\mathbb{R})$ and complex hyperplane min-max exceed the real-linear Lean 4 subset (`one_direction` formalizes the real codimension-1 obstruction) | ChatGPT (OpenAI) |
| Lemma 3.1 (Magnetic eigenpartner $w$, Jacobi moment identities, and discarded norm $D$) | new | Infinite-line weighted integral identities verified symbolically to zero residual in `code/derive_spitzer_identities.py`, not formalized in Mathlib | ChatGPT (OpenAI) |
| Lemma 4.1 (Analytic magnetic slope $r'(t) < 0$, conjugate $z = \mathrm{sech}(y)u$ $H^1$-regularity at $t = 0$, and $r'(0^+) < 0$) | new | Analytic perturbation theory, Young $L^1 * L^2$ tail estimates, and weak lower semicontinuity exceed the Lean 4 subset; conjugate tail ODE checked symbolically in `code/derive_spitzer_identities.py` | ChatGPT (OpenAI) |

Working records (literature, news, Zulip, and bibliography checks) are kept in the research repository outside any public release file list. The certified program outputs and SHA-256 checksums are in `results/` and `results/SHA256SUMS`.

## Adversarial Priority Audit (MT-433)

- Priority auditor model family: ChatGPT (OpenAI)
- Verdict: CLEAR
- Coverage: Checked full proof bodies and intermediate estimates of adjacent literature cited in `paper.md` (not merely titles and abstracts), including Spitzer (1942), Ledoux (1951), Elmegreen & Elmegreen (1978), Nakano (1988), Lubow & Pringle (1993), Nagai-Inutsuka-Miyama (1998, noting thick-layer cancellation vs Section 3.2 thin pressure-confined boundary motion), and Durrive-Keppens-Langer (2021), plus partial metadata and live Lean Zulip searches recorded in private repository logs kept outside any public release file list. No prior theorem establishing the matched two-mode finite-field enclosure or the explicit $O(t^{-2})$ remainder bound was found.

## Authorship

- Named author: Michaël Perreault, ORCID 0009-0003-0017-7658.
- AI tools were used under the author's direction, as described in the paper (`ChatGPT (OpenAI)`, `Gemini (Google)`, and `Qwen (Alibaba)`). None of them is a named author.
- Prior work by others is cited in the paper.
