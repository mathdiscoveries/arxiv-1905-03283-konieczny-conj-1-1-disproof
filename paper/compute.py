"""Hermetic exact computation and finite-prefix verification for Konieczny Conj. 1.1 disproof.

Independently verifies from scratch (zero floats in all exact identities and
assertions):
1. Combinatorial properties of the 12-word length-6 witness set
   witnessA = 1{0,1}^3 1 U 1{0,1}10{0,1}1 (cardinality, endpoints, max length,
   omission of 12 of 16 length-6 words including 100001).
2. Direct overlapping pattern counts #(v, n) in 0^{|v|-1}(n)_2 and exact match
   with the even/odd recurrences a(2n) = a(n) and a(2n+1) = eps(n) a(n) on
   0 <= n < 4096 (covering indices 0..8191).
3. Exact 8 x 32 = 256 two-scale functional equation checks for limValInt(m, r)
   and exact residue-class sum cancellation sum_{r=0}^{31} limValInt(m, r) = 0.
4. Exact integer m = 1 discrepancy bounds E_1(r, N)^2 <= 256^2 * N across all
   32 residues and all 1 <= N <= 2048 (indices up to 65,536), comparing observed
   maxima against the proven carry-depth caps (2, 6, 14, 30, 62, 256*sqrt(N))
   and checking E_1(31, N)^2 <= N at every 1 <= N <= 2048.
5. Exact rational correlation contrasts for Thue-Morse {1}, Rudin-Shapiro {11},
   the baseline length-5 set 1{0,1}^3 1, and two single-word mutations of
   witnessA (removing 101001 or adding 100001), solved exactly via Konieczny's
   linear recurrence system over Q across lags 1..32, with lag-1 values
   cross-checked directly against N = 65,536 empirical prefix means.
"""

from __future__ import annotations

# Standard Library
from fractions import Fraction

# First Party
from ouropen_emit import Emitter


WITNESS_A: tuple[tuple[int, ...], ...] = (
    (1, 0, 0, 0, 1),
    (1, 0, 0, 1, 1),
    (1, 0, 1, 0, 1),
    (1, 0, 1, 1, 1),
    (1, 1, 0, 0, 1),
    (1, 1, 0, 1, 1),
    (1, 1, 1, 0, 1),
    (1, 1, 1, 1, 1),
    (1, 0, 1, 0, 0, 1),
    (1, 0, 1, 0, 1, 1),
    (1, 1, 1, 0, 0, 1),
    (1, 1, 1, 0, 1, 1),
)


def bin_expansion(n: int) -> tuple[int, ...]:
    """Big-endian base-2 expansion of n without leading zeros; (0)_2 = ()."""
    if n == 0:
        return ()
    bits: list[int] = []
    x = n
    while x > 0:
        bits.append(x & 1)
        x >>= 1
    bits.reverse()
    return tuple(bits)


def factor_count(v: tuple[int, ...], w: tuple[int, ...]) -> int:
    """Overlapping occurrences of v as a contiguous factor of w."""
    lv = len(v)
    lw = len(w)
    if lv == 0:
        return lw + 1
    return sum(1 for i in range(lw - lv + 1) if w[i : i + lv] == v)


def pattern_count(v: tuple[int, ...], n: int) -> int:
    """#(v, n) = #(v, 0^{|v|-1} (n)_2)."""
    padded = (0,) * (len(v) - 1) + bin_expansion(n)
    return factor_count(v, padded)


def pattern_seq_direct(
    patterns: tuple[tuple[int, ...], ...], n: int
) -> int:
    """a_A(n) = (-1)^{sum_{v in A} #(v, n)} directly from the definition."""
    total = sum(pattern_count(v, n) for v in patterns)
    return -1 if (total & 1) else 1


def eps_bit_val(r: int) -> int:
    """Exact mod-2 bit formula for the odd-step multiplier of witnessA."""
    x = r % 32
    b4 = (x // 16) % 2
    b3 = (x // 8) % 2
    b2 = (x // 4) % 2
    b1 = (x // 2) % 2
    return (b3 + b4 * b2 * (1 - b1)) % 2


def eps_int(r: int) -> int:
    """32-periodic odd-step sign eps(r) in {-1, +1}."""
    return -1 if eps_bit_val(r) == 1 else 1


def eps_parity_int(b: int, r: int) -> int:
    """Step multiplier: 1 when appending bit 0, eps_int(r) when appending 1."""
    return 1 if (b % 2 == 0) else eps_int(r)


def lim_val_int(m: int, r: int) -> int:
    """Exact integer residue-class correlation limit v(m, r) in {-1, 0, 1}."""
    if m == 0:
        return 1
    if m == 1:
        if r % 2 == 0:
            return (eps_int(r // 2) + eps_int(r // 2 + 16)) // 2
        if r == 9:
            return 1
        if r == 25:
            return -1
        return 0
    if m == 3:
        if r == 8:
            return 1
        if r == 24:
            return -1
        return 0
    return 0


def odd_multiplier_table(
    patterns: tuple[tuple[int, ...], ...], mod_len: int
) -> list[int]:
    """Build exact 2^{mod_len}-periodic odd multiplier h_1(r) for any set A
    of words ending in 1 with max length <= mod_len + 1."""
    period = 1 << mod_len
    table: list[int] = []
    for r in range(period):
        bits = tuple((r >> (mod_len - 1 - i)) & 1 for i in range(mod_len))
        cnt = 0
        for v in patterns:
            prefix = v[:-1]
            lp = len(prefix)
            if lp == 0 or bits[mod_len - lp :] == prefix:
                cnt += 1
        table.append(-1 if (cnt & 1) else 1)
    return table


def generate_seq_from_table(h1: list[int], length: int) -> list[int]:
    """Generate a(0..length-1) via a(2n) = a(n), a(2n+1) = h1[n % P] a(n)."""
    mask = len(h1) - 1
    seq = [1] * length
    for n in range(1, length):
        half = n >> 1
        if n & 1:
            seq[n] = h1[half & mask] * seq[half]
        else:
            seq[n] = seq[half]
    return seq


def exact_lag1_residue_limits(h1: list[int]) -> list[Fraction]:
    """Solve the exact finite linear recurrence for lag-1 residue limits
    v(1, r) over Q (0 <= r < P = len(h1)), where a(2n)=a(n) and
    a(2n+1)=h1[n % P] a(n). For even r, v(1, r) = (h1[r/2] + h1[r/2 + P/2])/2;
    for odd r, 2 v(1, r) = h1[r//2] v(1, r//2) + h1[r//2 + P/2] v(1, r//2+P/2).
    """
    period = len(h1)
    half = period // 2
    vals: list[Fraction | None] = [None] * period

    # Level 0: even r (2-adic valuation of r+1 is 0)
    for r in range(0, period, 2):
        vals[r] = Fraction(h1[r // 2] + h1[r // 2 + half], 2)

    # Ascend carry levels for odd r < period - 1
    changed = True
    while changed:
        changed = False
        for r in range(1, period - 1, 2):
            if vals[r] is not None:
                continue
            r0 = r // 2
            r1 = r0 + half
            if vals[r0] is not None and vals[r1] is not None:
                # For odd r, r+1 is even, so epsParity(1, r0)*epsParity(0, r0+1) = h1[r0]
                vals[r] = (h1[r0] * vals[r0] + h1[r1] * vals[r1]) / 2
                changed = True

    # Self-loop at r = period - 1: r0 = half - 1, r1 = period - 1
    rm = period - 1
    r0 = rm // 2
    v_r0 = vals[r0]
    assert v_r0 is not None
    # 2 v(rm) = h1[r0] v(r0) + h1[rm] v(rm)  =>  (2 - h1[rm]) v(rm) = h1[r0] v(r0)
    vals[rm] = Fraction(h1[r0], 2 - h1[rm]) * v_r0

    out: list[Fraction] = []
    for v in vals:
        assert v is not None
        out.append(v)
    return out


def exact_residue_limits_up_to(
    h1: list[int], max_m: int
) -> list[list[Fraction]]:
    """Compute exact rational residue limits v(m, r) for 0 <= m <= max_m."""
    period = len(h1)
    half = period // 2
    v_all: list[list[Fraction]] = [[Fraction(1)] * period]
    if max_m >= 1:
        v_all.append(exact_lag1_residue_limits(h1))

    def step_sign(bit: int, idx: int) -> int:
        return 1 if (bit % 2 == 0) else h1[idx % period]

    for m in range(2, max_m + 1):
        row: list[Fraction] = []
        for r in range(period):
            r0 = r // 2
            r1 = r0 + half
            d = (r + m) // 2 - r0
            c1 = step_sign(r % 2, r0) * step_sign((r + m) % 2, r0 + d)
            c2 = step_sign(r % 2, r1) * step_sign((r + m) % 2, r1 + d)
            row.append((c1 * v_all[d][r0] + c2 * v_all[d][r1]) / 2)
        v_all.append(row)
    return v_all


def format_fraction_tex(frac: Fraction) -> str:
    """Format an exact Fraction cleanly for LaTeX tables."""
    if frac.denominator == 1:
        return f'${frac.numerator}$'
    sign = '-' if frac.numerator < 0 else ''
    return f'${sign}{abs(frac.numerator)}/{frac.denominator}$'


def format_signed_int(val: int) -> str:
    """Format -1, 0, +1 cleanly in LaTeX math."""
    if val > 0:
        return '$+1$'
    if val < 0:
        return '$-1$'
    return '$0$'


def main() -> None:
    em = Emitter()

    # 1. Combinatorial audit of witnessA
    w_set = set(WITNESS_A)
    assert len(w_set) == len(WITNESS_A) == 12
    len5 = [v for v in WITNESS_A if len(v) == 5]
    len6 = [v for v in WITNESS_A if len(v) == 6]
    assert len(len5) == 8
    assert len(len6) == 4
    assert max(len(v) for v in WITNESS_A) == 6
    assert all(
        v[0] == 1 and v[-1] == 1 and all(d in (0, 1) for d in v)
        for v in WITNESS_A
    )
    all_len6_1s1 = {
        (1, b3, b2, b1, b0, 1)
        for b3 in (0, 1)
        for b2 in (0, 1)
        for b1 in (0, 1)
        for b0 in (0, 1)
    }
    missing_len6 = sorted(all_len6_1s1 - w_set)
    assert len(missing_len6) == 12
    assert (1, 0, 0, 0, 0, 1) in missing_len6

    em.emit('witness_card', len(WITNESS_A))
    em.emit('witness_len5_count', len(len5))
    em.emit('witness_len6_count', len(len6))
    em.emit('witness_len6_total', len(all_len6_1s1))
    em.emit('witness_len6_missing', len(missing_len6))

    # 2. Direct recurrence & multiplier checks
    h1_witness = odd_multiplier_table(WITNESS_A, 5)
    assert h1_witness == [eps_int(r) for r in range(32)]
    flipped_residues = [
        r for r in range(32) if ((r // 16) % 2) * ((r // 4) % 2) * (1 - (r // 2) % 2) == 1
    ]
    assert flipped_residues == [20, 21, 28, 29]
    eps_plus_count = sum(1 for v in h1_witness if v == 1)
    eps_minus_count = sum(1 for v in h1_witness if v == -1)
    assert eps_plus_count == 16 and eps_minus_count == 16

    direct_check_n = 4096
    seq_direct = [pattern_seq_direct(WITNESS_A, n) for n in range(2 * direct_check_n)]
    seq_fast = generate_seq_from_table(h1_witness, 65536 + 64)
    assert seq_direct == seq_fast[: 2 * direct_check_n]
    for n in range(direct_check_n):
        assert seq_direct[2 * n] == seq_direct[n]
        assert seq_direct[2 * n + 1] == eps_int(n) * seq_direct[n]

    em.emit('direct_recurrence_pairs', direct_check_n, note='input_param:direct even/odd recurrence test pairs')
    em.emit('direct_indices_checked', len(seq_direct), note='input_param:direct pattern-count indices checked')
    em.emit('flipped_residue_count', len(flipped_residues))
    em.emit('eps_plus_count', eps_plus_count)
    em.emit('eps_minus_count', eps_minus_count)

    # 3. Exact 8 x 32 two-scale functional equation & residue sums
    rec_checks = 0
    for m in range(8):
        for r in range(32):
            r0 = r // 2
            r1 = r0 + 16
            d = (r + m) // 2 - r0
            c1 = eps_parity_int(r % 2, r0) * eps_parity_int((r + m) % 2, r0 + d)
            c2 = eps_parity_int(r % 2, r1) * eps_parity_int((r + m) % 2, r1 + d)
            lhs = 2 * lim_val_int(m, r)
            rhs = c1 * lim_val_int(d, r0) + c2 * lim_val_int(d, r1)
            assert lhs == rhs
            rec_checks += 1
    assert rec_checks == 256

    v_witness_exact = exact_residue_limits_up_to(h1_witness, 32)
    for m in range(33):
        for r in range(32):
            assert v_witness_exact[m][r] == Fraction(lim_val_int(m, r))
        if m >= 1:
            assert sum(v_witness_exact[m]) == Fraction(0)
            for r in range(16):
                assert v_witness_exact[m][r] + v_witness_exact[m][r + 16] == Fraction(0)

    lag1_plus = sum(1 for r in range(32) if lim_val_int(1, r) == 1)
    lag1_minus = sum(1 for r in range(32) if lim_val_int(1, r) == -1)
    lag1_zero = sum(1 for r in range(32) if lim_val_int(1, r) == 0)
    lag3_nonzero = sum(1 for r in range(32) if lim_val_int(3, r) != 0)
    assert lag1_plus == 7 and lag1_minus == 7 and lag1_zero == 18
    assert lag3_nonzero == 2

    em.emit('two_scale_checks', rec_checks)
    em.emit('lag1_plus_count', lag1_plus)
    em.emit('lag1_minus_count', lag1_minus)
    em.emit('lag1_zero_count', lag1_zero)

    # Emit compact 16-row paired residue table (r = 0..15 left, r+16 = 16..31 right)
    res_rows: list[str] = []
    for r in range(16):
        rp = r + 16
        res_rows.append(
            f'${r}$ & {format_signed_int(eps_int(r))} & '
            f'{format_signed_int(lim_val_int(1, r))} & '
            f'{format_signed_int(lim_val_int(3, r))} & '
            f'${rp}$ & {format_signed_int(eps_int(rp))} & '
            f'{format_signed_int(lim_val_int(1, rp))} & '
            f'{format_signed_int(lim_val_int(3, rp))} \\\\'
        )
    em.emit_table('residue_limit_rows', '\n'.join(res_rows))

    # 4. Exact integer m = 1 discrepancy bounds across 1 <= N <= 2048 (n < 65,536)
    n_blocks = 2048
    n_prefix = 32 * n_blocks
    assert n_prefix == 65536

    max_err_by_r: list[int] = [0] * 32
    all_32_proven_caps_pointwise = True
    err31_le_sqrt_pointwise = True
    max_err31_sq_over_n = Fraction(0)
    for r in range(32):
        running = 0
        v1 = lim_val_int(1, r)
        best = 0
        for k in range(n_blocks):
            n_val = k + 1
            idx = 32 * k + r
            running += seq_fast[idx] * seq_fast[idx + 1]
            err = abs(running - n_val * v1)
            if err > best:
                best = err
            if err * err > 256 * 256 * n_val:
                all_32_proven_caps_pointwise = False
            if r == 31:
                if err * err > n_val:
                    err31_le_sqrt_pointwise = False
                ratio_sq = Fraction(err * err, n_val)
                if ratio_sq > max_err31_sq_over_n:
                    max_err31_sq_over_n = ratio_sq
        max_err_by_r[r] = best

    # Verify proven caps hold pointwise at every 1 <= N <= 2048 (exact integer arithmetic)
    max_lvl0 = max(max_err_by_r[r] for r in range(32) if r % 2 == 0)
    max_lvl1 = max(max_err_by_r[r] for r in range(32) if r % 4 == 1)
    max_lvl2 = max(max_err_by_r[r] for r in range(32) if r % 8 == 3)
    max_lvl3 = max(max_err_by_r[r] for r in range(32) if r % 16 == 7)
    max_lvl4 = max_err_by_r[15]
    max_lvl5 = max_err_by_r[31]

    assert max_lvl0 <= 2
    assert max_lvl1 <= 6
    assert max_lvl2 <= 14
    assert max_lvl3 <= 30
    assert max_lvl4 <= 62
    assert all_32_proven_caps_pointwise
    assert err31_le_sqrt_pointwise
    assert max_err31_sq_over_n == Fraction(1, 1)

    em.emit('discrepancy_blocks', n_blocks, note='input_param:number of mod-32 blocks scanned for lag-1 discrepancy')
    em.emit('prefix_max_n', n_prefix, note='input_param:maximum dyadic prefix length 32 * discrepancy_blocks')
    em.emit('obs_err_lvl0', max_lvl0)
    em.emit('obs_err_lvl1', max_lvl1)
    em.emit('obs_err_lvl2', max_lvl2)
    em.emit('obs_err_lvl3', max_lvl3)
    em.emit('obs_err_lvl4', max_lvl4)
    em.emit('obs_err_lvl5', max_lvl5)
    em.emit('obs_err31_over_sqrt', int(max_err31_sq_over_n))

    # Check empirical correlations of witnessA across lags 1..32 at dyadic
    # N = 65,536 and non-dyadic N in {1000, 10000, 50000}
    max_emp_corr = Fraction(0)
    max_emp_lag = 1
    emp_corr_by_m: dict[int, Fraction] = {}
    for m in range(1, 33):
        s_val = sum(seq_fast[n] * seq_fast[n + m] for n in range(n_prefix))
        frac = Fraction(s_val, n_prefix)
        emp_corr_by_m[m] = frac
        if abs(frac) > max_emp_corr:
            max_emp_corr = abs(frac)
            max_emp_lag = m

    assert max_emp_corr == Fraction(0)

    nondyadic_stats: dict[int, tuple[Fraction, int]] = {}
    for n_nd in (1000, 10000, 50000):
        best_f = Fraction(0)
        best_m = 1
        for m in range(1, 33):
            s_val = sum(seq_fast[n] * seq_fast[n + m] for n in range(n_nd))
            frac = abs(Fraction(s_val, n_nd))
            if frac > best_f:
                best_f = frac
                best_m = m
        nondyadic_stats[n_nd] = (best_f, best_m)

    em.emit('emp_max_corr_65536', float(max_emp_corr), fmt='.6f')
    em.emit('emp_max_corr_1000', float(nondyadic_stats[1000][0]), fmt='.6f')
    em.emit('emp_max_corr_1000_lag', nondyadic_stats[1000][1])
    em.emit('emp_max_corr_10000', float(nondyadic_stats[10000][0]), fmt='.6f')
    em.emit('emp_max_corr_10000_lag', nondyadic_stats[10000][1])
    em.emit('emp_max_corr_50000', float(nondyadic_stats[50000][0]), fmt='.6f')
    em.emit('emp_max_corr_50000_lag', nondyadic_stats[50000][1])

    # 5. Control sequences & single-word mutation contrasts (exact Q solver!)
    base_len5 = tuple(len5)
    mut_drop = tuple(v for v in WITNESS_A if v != (1, 0, 1, 0, 0, 1))
    mut_add = WITNESS_A + ((1, 0, 0, 0, 0, 1),)
    thue_morse = ((1,),)
    rudin_shapiro = ((1, 1),)

    controls: list[tuple[str, tuple[tuple[int, ...], ...], int]] = [
        (r'Thue--Morse $\{1\}$', thue_morse, 1),
        (r'Rudin--Shapiro $\{11\}$', rudin_shapiro, 2),
        (r'Length-5 core $1\{0,1\}^3 1$', base_len5, 5),
        (r'Witness $\mathcal{A}^*$', WITNESS_A, 6),
        (r'$\mathcal{A}^* \setminus \{101001\}$', mut_drop, 6),
        (r'$\mathcal{A}^* \cup \{100001\}$', mut_add, 6),
    ]

    ctrl_rows: list[str] = []
    mut_drop_g1 = Fraction(0)
    mut_add_g1 = Fraction(0)
    mut_drop_max32 = Fraction(0)
    mut_drop_max32_lag = 0
    mut_add_max32 = Fraction(0)
    mut_add_max32_lag = 0
    for label, pats, ell in controls:
        mod_bits = max(1, ell - 1)
        h1_c = odd_multiplier_table(pats, mod_bits)
        v_c = exact_residue_limits_up_to(h1_c, 32)
        period_c = len(h1_c)
        gammas = {m: sum(v_c[m]) / period_c for m in range(1, 33)}
        g1, g2, g3, g4 = gammas[1], gammas[2], gammas[3], gammas[4]
        # Cross-check exact g1 against direct prefix mean at N = 65,536 (exact Fraction)
        seq_c = generate_seq_from_table(h1_c, n_prefix + 8)
        emp1 = Fraction(sum(seq_c[n] * seq_c[n + 1] for n in range(n_prefix)), n_prefix)
        assert abs(emp1 - g1) < Fraction(1, 100)

        if pats == mut_drop:
            mut_drop_g1 = g1
            assert g1 != 0
            mut_drop_max32_lag = max(range(1, 33), key=lambda m: abs(gammas[m]))
            mut_drop_max32 = abs(gammas[mut_drop_max32_lag])
            assert mut_drop_max32 == Fraction(1, 16) and mut_drop_max32_lag == 8
        elif pats == mut_add:
            mut_add_g1 = g1
            assert g1 != 0
            mut_add_max32_lag = max(range(1, 33), key=lambda m: abs(gammas[m]))
            mut_add_max32 = abs(gammas[mut_add_max32_lag])
            assert mut_add_max32 == Fraction(13, 512) and mut_add_max32_lag == 2
        elif pats == thue_morse:
            assert g1 == Fraction(-1, 3) and g2 == Fraction(-1, 3) and g4 == Fraction(-1, 3)
        elif pats in (rudin_shapiro, base_len5, WITNESS_A):
            assert all(gammas[m] == 0 for m in range(1, 33))

        ctrl_rows.append(
            f'{label} & ${len(pats)}$ & ${ell}$ & '
            f'{format_fraction_tex(g1)} & {format_fraction_tex(g2)} & '
            f'{format_fraction_tex(g3)} & {format_fraction_tex(g4)} \\\\'
        )

    em.emit_table('control_comparison_rows', '\n'.join(ctrl_rows))
    em.emit('mut_drop_g1_frac', mut_drop_g1)
    em.emit('mut_drop_g1_dec', float(mut_drop_g1), fmt='.6f')
    em.emit('mut_drop_max_frac', mut_drop_max32)
    em.emit('mut_add_max_frac', mut_add_max32)

    em.check('witness_card_eq_12', len(WITNESS_A) == 12)
    em.check('direct_recurrence_exact', seq_direct == seq_fast[: 2 * direct_check_n])
    em.check('two_scale_256_exact', rec_checks == 256)
    em.check('witness_residue_sums_zero_m1_to_32', all(sum(v_witness_exact[m]) == 0 for m in range(1, 33)))
    em.check('witness_antipodal_cancellation', all(v_witness_exact[m][r] + v_witness_exact[m][r + 16] == 0 for m in range(1, 33) for r in range(16)))
    em.check('dyadic_65536_exact_zero_m1_to_32', max_emp_corr == 0)
    em.check('nondyadic_50000_below_1e3', nondyadic_stats[50000][0] < Fraction(1, 1000))
    em.check(
        'discrepancy_caps_verified',
        max_lvl0 <= 2
        and max_lvl1 <= 6
        and max_lvl2 <= 14
        and max_lvl3 <= 30
        and max_lvl4 <= 62
        and all_32_proven_caps_pointwise
        and err31_le_sqrt_pointwise,
    )
    em.check(
        'mutants_break_noncorrelation',
        mut_drop_g1 != 0
        and mut_add_g1 != 0
        and mut_drop_max32 == Fraction(1, 16)
        and mut_drop_max32_lag == 8
        and mut_add_max32 == Fraction(13, 512)
        and mut_add_max32_lag == 2,
    )

    em.save()


if __name__ == '__main__':
    main()
