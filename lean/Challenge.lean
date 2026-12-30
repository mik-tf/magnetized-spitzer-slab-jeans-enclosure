import Mathlib

/-!
Compact statement-audit file (`Challenge.lean`) for:
  "Magnetized Spitzer Isothermal Slab: Rank-One Instability Uniqueness,
   Matched Two-Sided Enclosure, and Exact 1/t Coefficient"
-/

namespace SpitzerSlab

noncomputable def root (p g z : ℝ) : ℝ :=
  (p + z + Real.sqrt ((p - z) ^ 2 + 4 * g ^ 2)) / 2

theorem root_mono (p g z₁ z₂ : ℝ) (hg : 0 < g) (hz : z₁ ≤ z₂) :
    root p g z₁ ≤ root p g z₂ := by
  sorry

theorem root_plateau (p g m : ℝ) (hp : 0 ≤ p) (hm : 0 < m) (hg : g = p / Real.sqrt m) :
    root p g (p / m) = p * (1 + 1 / m) := by
  sorry

theorem compression (p g z : ℝ) (hg : 0 < g) :
    (∀ x y : ℝ, p * x ^ 2 + 2 * g * x * y + z * y ^ 2 ≤ root p g z * (x ^ 2 + y ^ 2)) ∧
    (∃ x y : ℝ, 0 < x ^ 2 + y ^ 2 ∧
      p * x ^ 2 + 2 * g * x * y + z * y ^ 2 = root p g z * (x ^ 2 + y ^ 2)) := by
  sorry

theorem one_direction {E : Type*} [AddCommGroup E] [Module ℝ E]
    (F : E →ₗ[ℝ] ℝ) (Q : E → ℝ)
    (h : ∀ x, F x = 0 → Q x ≤ 0)
    (u v : E) (hp : ∀ a b : ℝ, a ≠ 0 ∨ b ≠ 0 → 0 < Q (a • u + b • v)) :
    False := by
  sorry

theorem matched_error (p g a D T r : ℝ) (hg : 0 < g)
    (ha : 0 ≤ a) (hd : 0 ≤ D) (ht : 0 < T)
    (lo : root p g (p - a - D - T) ≤ r) (hi : r ≤ root p g (p - a - T)) :
    0 < r - p ∧ r - p ≤ g ^ 2 / T ∧
    g ^ 2 / T - (r - p) ≤ g ^ 2 * (a + D + g ^ 2 / T) / T ^ 2 := by
  sorry

end SpitzerSlab
