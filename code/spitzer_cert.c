#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/*
 * Zero-libm C99 directed-rounding IEEE-754 binary64 interval certifier
 * for the magnetized Spitzer isothermal slab:
 *   - Encloses P, g, D, a, U, L, R(L), R(U) across the 56-point rational (k, t) grid
 *   - Certifies P < R(L) <= R(U) <= P*(1 + 1/m) on all 56 grid points (t >= 0)
 *   - Certifies 0 < R(L) - P <= R(U) - P <= g^2/(C*t) and
 *     g^2/(C*t) - (R(L) - P) <= g^2*(a + D + g^2/(C*t))/(C*t)^2 on all 49 positive-t points
 *   - Runs paired control + sabotage + outward-decimal regression tests (--sabotage)
 *
 * Strictly zero libm (-lm not linked), zero hardware sqrt, zero FMA, zero x87.
 */

static uint32_t g_mxcsr_default = 0x1F80u;

static uint32_t read_mxcsr(void) {
    uint32_t m = 0;
    __asm__ __volatile__("stmxcsr %0" : "=m"(m));
    return m;
}

static void write_mxcsr(uint32_t m) {
    __asm__ __volatile__("ldmxcsr %0" : : "m"(m));
}

static void mxcsr_set_upward(void) {
    /* Standard IEEE-754 upward rounding (RC=+inf: 0x4000), all exceptions masked (0x1F80), FTZ=0, DAZ=0 */
    write_mxcsr(0x5F80u);
}

static void mxcsr_restore_nearest(void) {
    /* Standard IEEE-754 round-to-nearest-even, all exceptions masked, FTZ=0, DAZ=0 */
    write_mxcsr(0x1F80u);
}

/* Directed-rounding primitives under MXCSR RC = +inf (volatile blocks constant folding) */
static double up_add(double a, double b) {
    volatile double va = a, vb = b;
    return va + vb;
}
static double dn_add(double a, double b) {
    volatile double va = -a, vb = -b;
    return -(va + vb);
}
static double up_sub(double a, double b) {
    volatile double va = a, vb = b;
    return va - vb;
}
static double dn_sub(double a, double b) {
    volatile double va = -a, vb = -b;
    return -(va - vb);
}
static double up_mul(double a, double b) {
    volatile double va = a, vb = b;
    return va * vb;
}
static double dn_mul(double a, double b) {
    volatile double va = -a, vb = b;
    return -(va * vb);
}
static double up_div(double a, double b) {
    volatile double va = a, vb = b;
    return va / vb;
}
static double dn_div(double a, double b) {
    volatile double va = -a, vb = b;
    return -(va / vb);
}

typedef struct {
    double lo;
    double hi;
} iv_t;

static iv_t iv_point(double x) {
    iv_t r;
    r.lo = x;
    r.hi = x;
    return r;
}

static iv_t iv_rat(int64_t num, int64_t den) {
    iv_t r;
    r.lo = dn_div((double)num, (double)den);
    r.hi = up_div((double)num, (double)den);
    return r;
}

static iv_t iv_add(iv_t a, iv_t b) {
    iv_t r;
    r.lo = dn_add(a.lo, b.lo);
    r.hi = up_add(a.hi, b.hi);
    return r;
}

static iv_t iv_sub(iv_t a, iv_t b) {
    iv_t r;
    r.lo = dn_sub(a.lo, b.hi);
    r.hi = up_sub(a.hi, b.lo);
    return r;
}

static iv_t iv_mul(iv_t a, iv_t b) {
    double p1 = dn_mul(a.lo, b.lo), p2 = dn_mul(a.lo, b.hi);
    double p3 = dn_mul(a.hi, b.lo), p4 = dn_mul(a.hi, b.hi);
    double q1 = up_mul(a.lo, b.lo), q2 = up_mul(a.lo, b.hi);
    double q3 = up_mul(a.hi, b.lo), q4 = up_mul(a.hi, b.hi);
    double lo = p1;
    if (p2 < lo) lo = p2;
    if (p3 < lo) lo = p3;
    if (p4 < lo) lo = p4;
    double hi = q1;
    if (q2 > hi) hi = q2;
    if (q3 > hi) hi = q3;
    if (q4 > hi) hi = q4;
    iv_t r;
    r.lo = lo;
    r.hi = hi;
    return r;
}

static iv_t iv_div(iv_t a, iv_t b) {
    if (b.lo <= 0.0 && b.hi >= 0.0) {
        fprintf(stderr, "FATAL: division by interval straddling zero\n");
        exit(2);
    }
    iv_t inv;
    inv.lo = dn_div(1.0, b.hi);
    inv.hi = up_div(1.0, b.lo);
    return iv_mul(a, inv);
}

static iv_t iv_sqr(iv_t a) {
    if (a.lo >= 0.0) {
        iv_t r;
        r.lo = dn_mul(a.lo, a.lo);
        r.hi = up_mul(a.hi, a.hi);
        return r;
    }
    if (a.hi <= 0.0) {
        iv_t r;
        r.lo = dn_mul(a.hi, a.hi);
        r.hi = up_mul(a.lo, a.lo);
        return r;
    }
    double s1 = up_mul(a.lo, a.lo);
    double s2 = up_mul(a.hi, a.hi);
    iv_t r;
    r.lo = 0.0;
    r.hi = (s1 > s2) ? s1 : s2;
    return r;
}

static double step_ulp_down(double x) {
    uint64_t u = 0;
    if (x == 0.0) return -5e-324;
    memcpy(&u, &x, sizeof(u));
    if (x > 0.0) {
        u -= 1u;
    } else {
        u += 1u;
    }
    memcpy(&x, &u, sizeof(x));
    return x;
}

static double step_ulp_up(double x) {
    uint64_t u = 0;
    if (x == 0.0) return 5e-324;
    memcpy(&u, &x, sizeof(u));
    if (x > 0.0) {
        u += 1u;
    } else {
        u -= 1u;
    }
    memcpy(&x, &u, sizeof(x));
    return x;
}

/* Zero-libm, zero-hwsqrt outward-rounded interval square root for x.lo >= 0 */
static double scalar_sqrt_seed(double x) {
    if (x <= 0.0) return 0.0;
    uint64_t u = 0;
    memcpy(&u, &x, sizeof(u));
    uint64_t exp_bits = (u >> 52) & 0x7FFu;
    uint64_t half_exp = ((exp_bits - 1023) / 2 + 1023) & 0x7FFu;
    uint64_t seed_u = (half_exp << 52) | (u & 0x000FFFFFFFFFFFFFull);
    double s = 0.0;
    memcpy(&s, &seed_u, sizeof(s));
    if (s <= 0.0) s = 1.0;
    for (int i = 0; i < 10; i++) {
        volatile double sx = x / s;
        s = 0.5 * (s + sx);
    }
    return s;
}

static iv_t iv_sqrt(iv_t x) {
    if (x.lo < 0.0) {
        fprintf(stderr, "FATAL: iv_sqrt negative lower bound\n");
        exit(2);
    }
    double lo = 0.0;
    if (x.lo > 0.0) {
        lo = scalar_sqrt_seed(x.lo);
        /* Adjust downward if seed^2 > x.lo */
        for (int guard = 0; guard < 16 && up_mul(lo, lo) > x.lo; guard++) {
            lo = step_ulp_down(lo);
        }
        if (up_mul(lo, lo) > x.lo) {
            fprintf(stderr, "FATAL: iv_sqrt lo enclosure failed\n");
            exit(2);
        }
        /* Tighten upward while preserving up_mul(lo, lo) <= x.lo */
        for (int guard = 0; guard < 8; guard++) {
            double nxt = step_ulp_up(lo);
            if (up_mul(nxt, nxt) <= x.lo) lo = nxt;
            else break;
        }
    }
    double hi = 0.0;
    if (x.hi > 0.0) {
        hi = scalar_sqrt_seed(x.hi);
        for (int guard = 0; guard < 16 && dn_mul(hi, hi) < x.hi; guard++) {
            hi = step_ulp_up(hi);
        }
        if (dn_mul(hi, hi) < x.hi) {
            fprintf(stderr, "FATAL: iv_sqrt hi enclosure failed\n");
            exit(2);
        }
        for (int guard = 0; guard < 8; guard++) {
            double prv = step_ulp_down(hi);
            if (prv > 0.0 && dn_mul(prv, prv) >= x.hi) hi = prv;
            else break;
        }
    }
    iv_t r;
    r.lo = lo;
    r.hi = hi;
    return r;
}

/* Format strictly outward-rounded decimal bounds verified with strtod() under FE_TONEAREST */
static void fmt_outward_dec(double lo, double hi, char *lo_buf, size_t lo_sz, char *hi_buf, size_t hi_sz) {
    mxcsr_restore_nearest();
    double v_lo = lo;
    int ok_lo = 0;
    for (int i = 0; i < 16; i++) {
        snprintf(lo_buf, lo_sz, "%.10f", v_lo);
        double back = strtod(lo_buf, NULL);
        if (back < lo) {
            ok_lo = 1;
            break;
        }
        v_lo -= 1e-10;
    }
    if (!ok_lo) {
        fprintf(stderr, "FATAL: fmt_outward_dec lower bound exhaustion\n");
        exit(2);
    }
    double v_hi = hi;
    int ok_hi = 0;
    for (int i = 0; i < 16; i++) {
        snprintf(hi_buf, hi_sz, "%.10f", v_hi);
        double back = strtod(hi_buf, NULL);
        if (back > hi) {
            ok_hi = 1;
            break;
        }
        v_hi += 1e-10;
    }
    if (!ok_hi) {
        fprintf(stderr, "FATAL: fmt_outward_dec upper bound exhaustion\n");
        exit(2);
    }
    mxcsr_set_upward();
}

typedef struct {
    iv_t m, C, P, g, D, a, U, L, RL, RU, P_plat;
    iv_t dL, dU; /* cancellation-free R(z) - P */
    iv_t T, g2_over_T, rem_L, rem_hi_bound;
} cert_state_t;

static cert_state_t compute_state(int64_t k_num, int64_t k_den, int64_t t_num, int64_t t_den, int drop_D, int flip_U_sign) {
    iv_t k = iv_rat(k_num, k_den);
    iv_t t = iv_rat(t_num, t_den);
    iv_t one = iv_point(1.0);
    iv_t two = iv_point(2.0);
    iv_t three = iv_point(3.0);
    iv_t four = iv_point(4.0);

    cert_state_t s;
    s.m = iv_add(iv_mul(two, k), three);                         /* 2k + 3 */
    s.C = iv_mul(iv_add(k, one), iv_add(k, two));                /* (k+1)(k+2) */
    s.P = iv_div(iv_mul(iv_mul(k, iv_sub(one, k)), iv_add(k, two)), iv_add(k, one));
    s.g = iv_div(s.P, iv_sqrt(s.m));                             /* P / sqrt(m) */

    if (drop_D) {
        s.D = iv_point(0.0);
    } else {
        iv_t kp3 = iv_add(k, three);
        iv_t D_num = iv_mul(iv_mul(two, iv_sqr(kp3)), iv_sub(s.m, one));
        iv_t D_den = iv_mul(s.m, iv_add(s.m, two));
        s.D = iv_div(D_num, D_den);
    }

    iv_t P_over_m = iv_div(s.P, s.m);
    s.a = iv_sub(s.P, P_over_m);                                 /* P - P/m */
    iv_t Ct = iv_mul(s.C, t);
    s.U = flip_U_sign ? iv_add(P_over_m, Ct) : iv_sub(P_over_m, Ct);
    s.L = iv_sub(s.U, s.D);

    /* Cancellation-free R(z) - P = 2 g^2 / (Delta + sqrt(Delta^2 + 4 g^2)), Delta = P - z */
    iv_t g2 = iv_sqr(s.g);
    iv_t two_g2 = iv_mul(two, g2);
    iv_t four_g2 = iv_mul(four, g2);

    iv_t delta_L = iv_sub(s.P, s.L);
    iv_t rad_L = iv_sqrt(iv_add(iv_sqr(delta_L), four_g2));
    iv_t den_L = iv_add(delta_L, rad_L);
    s.dL = iv_div(two_g2, den_L);
    s.RL = iv_add(s.P, s.dL);

    iv_t delta_U = iv_sub(s.P, s.U);
    iv_t rad_U = iv_sqrt(iv_add(iv_sqr(delta_U), four_g2));
    iv_t den_U = iv_add(delta_U, rad_U);
    s.dU = iv_div(two_g2, den_U);
    s.RU = iv_add(s.P, s.dU);

    s.P_plat = iv_mul(s.P, iv_add(one, iv_div(one, s.m)));
    s.T = Ct;
    if (t_num > 0) {
        s.g2_over_T = iv_div(g2, s.T);
        /* Exact cancellation-free g^2/T - dL = dL * (a + D + dL) / T */
        iv_t loss_plus_a = iv_add(s.a, s.D);
        s.rem_L = iv_div(iv_mul(s.dL, iv_add(loss_plus_a, s.dL)), s.T);
        iv_t num = iv_mul(g2, iv_add(loss_plus_a, s.g2_over_T));
        s.rem_hi_bound = iv_div(num, iv_sqr(s.T));
    } else {
        s.g2_over_T = iv_point(0.0);
        s.rem_L = iv_point(0.0);
        s.rem_hi_bound = iv_point(0.0);
    }
    return s;
}

static int verify_enclosure(const cert_state_t *s, int has_t_pos, const iv_t *claimed_r, const iv_t *claimed_rem_cap) {
    /* 0. Sanity: computed bounds must be ordered and non-NaN (all grid inputs are finite rationals) */
    if (!(s->P.lo <= s->P.hi && s->RL.lo <= s->RL.hi && s->RU.lo <= s->RU.hi && s->P_plat.lo <= s->P_plat.hi)) return 1;

    /* 1. P < R(L) <= R(U) <= P*(1 + 1/m) (strictly < for t > 0; overlapping at exact t = 0 equality R(P/m) = P*(1+1/m)) */
    if (!(s->P.hi < s->RL.lo)) return 1;
    if (!(s->RL.lo <= s->RU.hi && s->RL.hi <= s->RU.lo)) return 2;
    if (has_t_pos) {
        if (!(s->RU.hi < s->P_plat.lo)) return 3;
    } else {
        if (!(s->RU.lo <= s->P_plat.hi && s->P_plat.lo <= s->RU.hi)) return 3;
    }

    /* 2. Check optional claimed r interval is well-ordered and contained inside [RL.lo, RU.hi] */
    if (claimed_r != NULL) {
        if (!(claimed_r->lo <= claimed_r->hi) || claimed_r->lo < s->RL.lo || claimed_r->hi > s->RU.hi) return 4;
    }

    /* 3. For t > 0: check cancellation-free remainder bounds using upper <= lower endpoint comparisons */
    if (has_t_pos) {
        if (!(0.0 < s->dL.lo)) return 5;
        if (!(s->dU.hi <= s->g2_over_T.lo)) return 6;
        if (!(s->rem_L.hi <= s->rem_hi_bound.lo)) return 7;
        if (claimed_rem_cap != NULL) {
            if (!(claimed_rem_cap->lo <= claimed_rem_cap->hi) || s->rem_L.hi > claimed_rem_cap->lo) return 8;
        }
    }
    return 0;
}

static int run_grid(int verbose) {
    const int64_t k_nums[] = {1, 1, 1, 1, 3, 9, 19};
    const int64_t k_dens[] = {20, 10, 4, 2, 4, 10, 20};
    const int64_t t_nums[] = {0, 1, 1, 1, 1, 10, 100, 1000};
    const int64_t t_dens[] = {1, 1000, 100, 10, 1, 1, 1, 1};
    int nk = (int)(sizeof(k_nums) / sizeof(k_nums[0]));
    int nt = (int)(sizeof(t_nums) / sizeof(t_nums[0]));
    int total = 0;

    for (int ik = 0; ik < nk; ik++) {
        for (int it = 0; it < nt; it++) {
            cert_state_t s = compute_state(k_nums[ik], k_dens[ik], t_nums[it], t_dens[it], 0, 0);
            int rc = verify_enclosure(&s, t_nums[it] > 0, NULL, NULL);
            if (rc != 0) {
                fprintf(stderr, "FAIL grid k=%lld/%lld t=%lld/%lld rc=%d\n",
                        (long long)k_nums[ik], (long long)k_dens[ik],
                        (long long)t_nums[it], (long long)t_dens[it], rc);
                return 1;
            }
            total++;
            if (verbose && (it == 0 || it == 4 || it == 7)) {
                char rl_lo[64], rl_hi[64], ru_lo[64], ru_hi[64];
                fmt_outward_dec(s.RL.lo, s.RL.hi, rl_lo, sizeof(rl_lo), rl_hi, sizeof(rl_hi));
                fmt_outward_dec(s.RU.lo, s.RU.hi, ru_lo, sizeof(ru_lo), ru_hi, sizeof(ru_hi));
                printf("CERT k=%lld/%lld t=%lld/%lld | RL=[%s,%s] (%a,%a) | RU=[%s,%s] (%a,%a)",
                       (long long)k_nums[ik], (long long)k_dens[ik],
                       (long long)t_nums[it], (long long)t_dens[it],
                       rl_lo, rl_hi, s.RL.lo, s.RL.hi,
                       ru_lo, ru_hi, s.RU.lo, s.RU.hi);
                if (t_nums[it] > 0) {
                    char rb_lo[64], rb_hi[64];
                    fmt_outward_dec(s.rem_hi_bound.lo, s.rem_hi_bound.hi, rb_lo, sizeof(rb_lo), rb_hi, sizeof(rb_hi));
                    printf(" | rem<=%s (%a)", rb_hi, s.rem_hi_bound.hi);
                }
                printf("\n");
            }
        }
    }
    printf("GRID_PASS count=%d\n", total);
    return 0;
}

static int run_sabotage_suite(void) {
    int passed = 0;

    /* Pair 1: Valid r at k=1/2, t=1 vs sabotage below P (0.416576 < 5/12) */
    {
        cert_state_t s = compute_state(1, 2, 1, 1, 0, 0);
        iv_t valid_r = iv_rat(42437435, 100000000);
        iv_t bad_r = iv_rat(416576, 1000000);
        int rc_ctrl = verify_enclosure(&s, 1, &valid_r, NULL);
        int rc_mut = verify_enclosure(&s, 1, &bad_r, NULL);
        if (rc_ctrl != 0 || rc_mut != 4) {
            fprintf(stderr, "FAIL sabotage pair 1: ctrl=%d mut=%d (expected 4)\n", rc_ctrl, rc_mut);
            return 1;
        }
        printf("SABOTAGE_PAIR_1 PASS (control_rc=%d, rejected_below_P_rc=%d)\n", rc_ctrl, rc_mut);
        passed++;
    }

    /* Pair 2: Valid r at k=1/2, t=1 vs sabotage above R(U) (0.443 > R(U)) */
    {
        cert_state_t s = compute_state(1, 2, 1, 1, 0, 0);
        iv_t valid_r = iv_rat(42437435, 100000000);
        iv_t bad_r = iv_rat(443, 1000);
        int rc_ctrl = verify_enclosure(&s, 1, &valid_r, NULL);
        int rc_mut = verify_enclosure(&s, 1, &bad_r, NULL);
        if (rc_ctrl != 0 || rc_mut != 4) {
            fprintf(stderr, "FAIL sabotage pair 2: ctrl=%d mut=%d (expected 4)\n", rc_ctrl, rc_mut);
            return 1;
        }
        printf("SABOTAGE_PAIR_2 PASS (control_rc=%d, rejected_above_RU_rc=%d)\n", rc_ctrl, rc_mut);
        passed++;
    }

    /* Pair 3: Valid remainder bound with full D vs sabotage dropping D=0 in bound */
    {
        cert_state_t s_ctrl = compute_state(1, 2, 10, 1, 0, 0);
        cert_state_t s_drop = compute_state(1, 2, 10, 1, 1, 0);
        int rc_ctrl = verify_enclosure(&s_ctrl, 1, NULL, &s_ctrl.rem_hi_bound);
        int rc_mut = verify_enclosure(&s_ctrl, 1, NULL, &s_drop.rem_hi_bound);
        if (rc_ctrl != 0 || rc_mut != 8) {
            fprintf(stderr, "FAIL sabotage pair 3: ctrl=%d mut=%d (expected 8)\n", rc_ctrl, rc_mut);
            return 1;
        }
        printf("SABOTAGE_PAIR_3 PASS (control_rc=%d, rejected_dropped_D_rc=%d)\n", rc_ctrl, rc_mut);
        passed++;
    }

    /* Pair 4: Valid U = P/m - Ct vs sabotage flipped magnetic sign U = P/m + Ct */
    {
        cert_state_t s_ctrl = compute_state(1, 2, 1, 1, 0, 0);
        cert_state_t s_flip = compute_state(1, 2, 1, 1, 0, 1);
        int rc_ctrl = verify_enclosure(&s_ctrl, 1, NULL, NULL);
        int rc_mut = verify_enclosure(&s_flip, 1, NULL, NULL);
        if (rc_ctrl != 0 || rc_mut != 3) {
            fprintf(stderr, "FAIL sabotage pair 4: ctrl=%d mut=%d (expected 3)\n", rc_ctrl, rc_mut);
            return 1;
        }
        printf("SABOTAGE_PAIR_4 PASS (control_rc=%d, rejected_flipped_U_rc=%d)\n", rc_ctrl, rc_mut);
        passed++;
    }

    /* Pair 5: Regression test rejecting wide overlapping interval [0, 1] at (1/2, 1) */
    {
        cert_state_t s = compute_state(1, 2, 1, 1, 0, 0);
        iv_t valid_r = iv_rat(42437435, 100000000);
        iv_t wide_r = {0.0, 1.0};
        int rc_ctrl = verify_enclosure(&s, 1, &valid_r, NULL);
        int rc_mut = verify_enclosure(&s, 1, &wide_r, NULL);
        if (rc_ctrl != 0 || rc_mut != 4) {
            fprintf(stderr, "FAIL sabotage pair 5: ctrl=%d mut=%d (expected 4)\n", rc_ctrl, rc_mut);
            return 1;
        }
        printf("SABOTAGE_PAIR_5 PASS (control_rc=%d, rejected_wide_overlap_rc=%d)\n", rc_ctrl, rc_mut);
        passed++;
    }

    /* Pair 6: Decimal outward-rounding regression on binary64 0.3 (< 3/10) */
    {
        char lo_buf[64], hi_buf[64];
        double v03 = 0.3;
        fmt_outward_dec(v03, v03, lo_buf, sizeof(lo_buf), hi_buf, sizeof(hi_buf));
        mxcsr_restore_nearest();
        double d_lo = strtod(lo_buf, NULL);
        double d_hi = strtod(hi_buf, NULL);
        mxcsr_set_upward();
        if (!(d_lo < v03 && d_hi > v03)) {
            fprintf(stderr, "FAIL decimal outward rounding on 0.3: lo=%s hi=%s\n", lo_buf, hi_buf);
            return 1;
        }
        printf("SABOTAGE_PAIR_6 PASS (dec_0.3_outward=[%s,%s])\n", lo_buf, hi_buf);
        passed++;
    }

    printf("SABOTAGE_SUITE_PASS pairs=%d\n", passed);
    return 0;
}

int main(int argc, char **argv) {
    g_mxcsr_default = read_mxcsr();
    mxcsr_set_upward();

    int do_sabotage = 0;
    for (int i = 1; i < argc; i++) {
        if (strcmp(argv[i], "--sabotage") == 0) do_sabotage = 1;
    }

    if (run_grid(1) != 0) return 1;
    if (do_sabotage) {
        if (run_sabotage_suite() != 0) return 1;
    }

    mxcsr_restore_nearest();
    return 0;
}
