# Magnetized Spitzer Isothermal Slab: Rank-One Instability Uniqueness, Matched Two-Sided Enclosure, and Exact 1/t Coefficient

Michaël Perreault (ORCID 0009-0003-0017-7658), Independent researcher

Version 1.0.1, 2026-12-31.

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25822575.svg)](https://doi.org/10.5281/zenodo.25822575)

A variational, spectral, Lean 4, and directed-rounding C99 proof for linearized ideal isothermal magnetohydrodynamic Jeans instability of the Spitzer equilibrium `\rho_0(y) = \mathrm{sech}^2 y` threaded by a uniform horizontal magnetic field `B_0 \hat{x}` (`t = B_0^2 >= 0`, unit magnetic permeability, parallel wavenumber `0 < k < 1`).

## Main results

- **Field-invariant cutoff, rank-one uniqueness, and strict monotonicity (Theorem 1.1(1)):** Rotating the horizontal phase reduces parallel perturbations to maximizing `<h, Q h>_X - t b(v)` over `||x||_X^2 + ||v||_X^2 = 1`. Supersymmetric factorization of `H - 2 \rho_0` and Birman-Schwinger transfer establish `N_{\mathrm{unst}}(k, t) = 1_{(0,1)}(k)` with a unique simple growing mode `r(t) = s^2 > 0` for `0 < k < 1`, strictly decreasing `r'(t) < 0` for `t > 0`, and an `H^1`-regular right derivative `r'(0^+) < 0`.
- **Matched two-sided finite-field enclosure (Theorem 1.1(2)):** Using the unique positive mode `f \propto \mathrm{sech}^k y` and its magnetic eigenpartner `w = f'/||f'||_X`, the larger characteristic roots `R(L)` and `R(U)` of the lower and upper `2 x 2` comparison matrices satisfy `P < R(L) <= r(t) <= R(U) <= P(1 + 1/m)` for all `t >= 0` and all `0 < k < 1`.
- **Exact `1/t` coefficient and explicit `O(t^{-2})` remainder band (Theorem 1.1(3)):** For every `t > 0`, `-g^2(a + D + g^2/(Ct))/(Ct)^2 <= r(t) - (P + g^2/(Ct)) <= 0`, giving `r(t) = P + P^2/(m C t) + O_k(t^{-2})`.

## Contents

- `magnetized-spitzer-slab-jeans-enclosure.pdf` and `paper.md`: the research paper.
- `intro/`: a plain-language companion introduction (`intro.md`, `intro.pdf`) and figure (`intro/figures/make_intro_figure.py`).
- `figures/`: the manuscript figures and `figures/make_figures.py`.
- `lean/`: Lean 4.36.0 formalization (`lean/Challenge.lean`, `lean/SpitzerSlab/Theorems.lean`, `lean/AxiomsCheck.lean`, `lean/lakefile.lean`, `lean/lake-manifest.json`, `lean/lean-toolchain`).
- `code/`: symbolic identity verifier (`code/derive_spitzer_identities.py`), Gauss-Jacobi and finite-difference spectral cross-check (`code/verify_spitzer_spectral.py`), zero-libm C99 interval certifier (`code/spitzer_cert.c`), and replay script (`code/replay.sh`).
- `results/`: certified outputs (`results/results_spitzer_cert.txt`, `results/audit_cert.txt`, `results/audit_cert_gcc13.txt`, `results/derive_spitzer_identities.txt`, `results/verify_spitzer_spectral.txt`, `results/lean_axioms_check.txt`, `results/leanchecker_check.txt`, `results/lean_challenge_check.json`, `results/boundary_scan.txt`) and `results/SHA256SUMS`.
- `PROVENANCE.md`: timeline, unformalized-prose inventory, and authorship record.

## Verification

On x86-64 Linux with `gcc`, `objdump`, `nm`, and Python 3 (with `sympy`, `numpy`):

```bash
bash code/replay.sh <out_dir>
RUN_PYTHON=1 bash code/replay.sh <out_dir>
```

Passing `<out_dir>` writes replay outputs into an isolated directory without touching `results/`; omitting `<out_dir>` writes into `results/`. `code/replay.sh` compiles `code/spitzer_cert.c` at `-O0`, `-O2`, and `UBSan` (plus `UBSan+ASan` when `ulimit -v` is `unlimited`) under strict IEEE-754 flags (`-std=c99 -Wall -Wextra -Werror -ffp-contract=off -frounding-math -fno-fast-math -mno-fma -mno-80387 -fno-builtin`, no `-lm`), checks zero FMA, zero hardware `sqrt`, zero x87, and zero `libm` symbols, verifies `-O0 == -O2 == UBSan` payload SHA-256 identity across 56 `(k, t)` grid points, and runs five sabotage mutations and one outward decimal-rounding regression test (matching payload SHA-256 digests verified under both GCC 15.2.0 and GCC 13.3.0). Setting `RUN_PYTHON=1` re-runs the 26-identity SymPy check and the Gauss-Jacobi / finite-difference spectral cross-check. On a Lean 4.36.0 + Mathlib `v4.36.0` host, `cd lean && lake build && lake env lean AxiomsCheck.lean && lake env leanchecker SpitzerSlab.Theorems` verifies all five formalized theorems with zero `sorry` and standard axioms only.

## Licenses

The manuscripts and figures are under CC BY 4.0 (`LICENSE-paper.md`). The code and Lean 4 formalization are under the MIT license (`LICENSE`).
