import Mathlib

namespace SpitzerSlab

noncomputable def root (p g z : ℝ) : ℝ :=
  (p + z + Real.sqrt ((p - z) ^ 2 + 4 * g ^ 2)) / 2

lemma root_char (p g z : ℝ) :
    (root p g z - p) * (root p g z - z) = g ^ 2 := by
  unfold root
  have hnonneg : 0 ≤ (p - z) ^ 2 + 4 * g ^ 2 := by positivity
  have hsq : Real.sqrt ((p - z) ^ 2 + 4 * g ^ 2) ^ 2 = (p - z) ^ 2 + 4 * g ^ 2 :=
    Real.sq_sqrt hnonneg
  nlinarith

lemma root_gt (p g z : ℝ) (hg : 0 < g) :
    p < root p g z ∧ z < root p g z := by
  unfold root
  have hpos : 0 < (p - z) ^ 2 + 4 * g ^ 2 := by positivity
  have hsq : Real.sqrt ((p - z) ^ 2 + 4 * g ^ 2) ^ 2 = (p - z) ^ 2 + 4 * g ^ 2 :=
    Real.sq_sqrt hpos.le
  have hgt : (p - z) ^ 2 < Real.sqrt ((p - z) ^ 2 + 4 * g ^ 2) ^ 2 := by
    rw [hsq]
    nlinarith [sq_pos_of_pos hg]
  have hd_nonneg : 0 ≤ Real.sqrt ((p - z) ^ 2 + 4 * g ^ 2) := Real.sqrt_nonneg _
  have h1 : p - z < Real.sqrt ((p - z) ^ 2 + 4 * g ^ 2) := by nlinarith
  have h2 : z - p < Real.sqrt ((p - z) ^ 2 + 4 * g ^ 2) := by nlinarith
  constructor <;> linarith

theorem root_mono (p g z₁ z₂ : ℝ) (hg : 0 < g) (hz : z₁ ≤ z₂) :
    root p g z₁ ≤ root p g z₂ := by
  by_contra hlt
  push Not at hlt
  have h1 := root_gt p g z₁ hg
  have h2 := root_gt p g z₂ hg
  have hc1 := root_char p g z₁
  have hc2 := root_char p g z₂
  have ha : 0 < root p g z₂ - p := by linarith
  have hb : 0 ≤ root p g z₂ - z₂ := by linarith
  have hpa : root p g z₂ - p < root p g z₁ - p := by linarith
  have hpb : root p g z₂ - z₂ < root p g z₁ - z₁ := by linarith
  have hprod : (root p g z₂ - p) * (root p g z₂ - z₂) < (root p g z₁ - p) * (root p g z₁ - z₁) :=
    mul_lt_mul' hpa.le hpb hb (by linarith)
  linarith

theorem root_plateau (p g m : ℝ) (hp : 0 ≤ p) (hm : 0 < m) (hg : g = p / Real.sqrt m) :
    root p g (p / m) = p * (1 + 1 / m) := by
  unfold root
  subst hg
  have hm_ne : m ≠ 0 := hm.ne'
  have hsqrt : Real.sqrt m ^ 2 = m := Real.sq_sqrt hm.le
  have hinside : (p - p / m) ^ 2 + 4 * (p / Real.sqrt m) ^ 2 = (p * (1 + 1 / m)) ^ 2 := by
    field_simp [hm_ne]
    rw [hsqrt]
    ring
  rw [hinside, Real.sqrt_sq (by positivity)]
  field_simp [hm_ne]
  ring

theorem compression (p g z : ℝ) (hg : 0 < g) :
    (∀ x y : ℝ, p * x ^ 2 + 2 * g * x * y + z * y ^ 2 ≤ root p g z * (x ^ 2 + y ^ 2)) ∧
    (∃ x y : ℝ, 0 < x ^ 2 + y ^ 2 ∧
      p * x ^ 2 + 2 * g * x * y + z * y ^ 2 = root p g z * (x ^ 2 + y ^ 2)) := by
  set r := root p g z
  have hrp : 0 < r - p := sub_pos.mpr (root_gt p g z hg).1
  have hchar : (r - p) * (r - z) = g ^ 2 := root_char p g z
  constructor
  · intro x y
    have hsq : 0 ≤ ((r - p) * x - g * y) ^ 2 := sq_nonneg _
    have hid : (r - p) * (r * (x ^ 2 + y ^ 2) - (p * x ^ 2 + 2 * g * x * y + z * y ^ 2)) =
        ((r - p) * x - g * y) ^ 2 + ((r - p) * (r - z) - g ^ 2) * y ^ 2 := by ring
    rw [hchar, sub_self, zero_mul, add_zero] at hid
    have hnonneg : 0 ≤ (r - p) * (r * (x ^ 2 + y ^ 2) - (p * x ^ 2 + 2 * g * x * y + z * y ^ 2)) := by
      linarith
    have hdiff : 0 ≤ r * (x ^ 2 + y ^ 2) - (p * x ^ 2 + 2 * g * x * y + z * y ^ 2) :=
      nonneg_of_mul_nonneg_right hnonneg hrp
    linarith
  · refine ⟨g, r - p, ?_, ?_⟩
    · positivity
    · have hid : (r - p) * (r * (g ^ 2 + (r - p) ^ 2) - (p * g ^ 2 + 2 * g * g * (r - p) + z * (r - p) ^ 2)) =
          ((r - p) * g - g * (r - p)) ^ 2 + ((r - p) * (r - z) - g ^ 2) * (r - p) ^ 2 := by ring
      rw [hchar, sub_self, zero_mul, add_zero] at hid
      have hzero : (r - p) * (r * (g ^ 2 + (r - p) ^ 2) - (p * g ^ 2 + 2 * g * g * (r - p) + z * (r - p) ^ 2)) = 0 := by
        nlinarith [show ((r - p) * g - g * (r - p)) ^ 2 = 0 by ring]
      rcases mul_eq_zero.mp hzero with hbad | hok
      · exact absurd hbad hrp.ne'
      · linarith

theorem one_direction {E : Type*} [AddCommGroup E] [Module ℝ E]
    (F : E →ₗ[ℝ] ℝ) (Q : E → ℝ)
    (h : ∀ x, F x = 0 → Q x ≤ 0)
    (u v : E) (hp : ∀ a b : ℝ, a ≠ 0 ∨ b ≠ 0 → 0 < Q (a • u + b • v)) :
    False := by
  by_cases hFu : F u = 0
  · have hpos := hp 1 0 (Or.inl one_ne_zero)
    simp only [one_smul, zero_smul, add_zero] at hpos
    exact absurd hpos (not_lt_of_ge (h u hFu))
  · have hpos := hp (F v) (-F u) (Or.inr (neg_ne_zero.mpr hFu))
    have hF0 : F (F v • u + (-F u) • v) = 0 := by
      simp only [map_add, map_smul, smul_eq_mul]
      ring
    exact absurd hpos (not_lt_of_ge (h _ hF0))

theorem matched_error (p g a D T r : ℝ) (hg : 0 < g)
    (ha : 0 ≤ a) (hd : 0 ≤ D) (ht : 0 < T)
    (lo : root p g (p - a - D - T) ≤ r) (hi : r ≤ root p g (p - a - T)) :
    0 < r - p ∧ r - p ≤ g ^ 2 / T ∧
    g ^ 2 / T - (r - p) ≤ g ^ 2 * (a + D + g ^ 2 / T) / T ^ 2 := by
  set rL := root p g (p - a - D - T)
  set rU := root p g (p - a - T)
  set dL := rL - p
  set dU := rU - p
  have hdL_pos : 0 < dL := sub_pos.mpr (root_gt p g (p - a - D - T) hg).1
  have hdU_pos : 0 < dU := sub_pos.mpr (root_gt p g (p - a - T) hg).1
  have hcL : dL * (dL + a + D + T) = g ^ 2 := by
    have := root_char p g (p - a - D - T)
    linarith [show rL - (p - a - D - T) = dL + a + D + T by ring]
  have hcU : dU * (dU + a + T) = g ^ 2 := by
    have := root_char p g (p - a - T)
    linarith [show rU - (p - a - T) = dU + a + T by ring]
  have hdU_le : dU ≤ g ^ 2 / T := by
    rw [le_div_iff₀ ht]
    nlinarith
  have hdL_le : dL ≤ g ^ 2 / T := by
    rw [le_div_iff₀ ht]
    nlinarith
  have h1 : 0 < r - p := by linarith
  have h2 : r - p ≤ g ^ 2 / T := by linarith
  have h3 : g ^ 2 / T - (r - p) ≤ g ^ 2 * (a + D + g ^ 2 / T) / T ^ 2 := by
    have hremL : g ^ 2 / T - dL = dL * (a + D + dL) / T := by
      field_simp [ht.ne']
      linarith
    have hnum : dL * (a + D + dL) ≤ (g ^ 2 / T) * (a + D + g ^ 2 / T) := by
      apply mul_le_mul hdL_le (by linarith) (by linarith) (by positivity)
    have hdiv : dL * (a + D + dL) / T ≤ (g ^ 2 / T) * (a + D + g ^ 2 / T) / T :=
      div_le_div_of_nonneg_right hnum ht.le
    have heq : (g ^ 2 / T) * (a + D + g ^ 2 / T) / T = g ^ 2 * (a + D + g ^ 2 / T) / T ^ 2 := by
      field_simp [ht.ne']
    linarith
  exact ⟨h1, h2, h3⟩

end SpitzerSlab
