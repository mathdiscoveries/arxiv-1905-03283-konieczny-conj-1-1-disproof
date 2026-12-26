#!/usr/bin/env python3
"""Generate 2-panel empirical correlation decay and carry-depth discrepancy figure."""

from __future__ import annotations

# Standard Library
from pathlib import Path

# Third Party
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np


WITNESS_A = (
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


def odd_multiplier_table(patterns: tuple[tuple[int, ...], ...], mod_len: int) -> np.ndarray:
    period = 1 << mod_len
    out = np.ones(period, dtype=np.int8)
    for r in range(period):
        bits = tuple((r >> (mod_len - 1 - i)) & 1 for i in range(mod_len))
        cnt = 0
        for v in patterns:
            prefix = v[:-1]
            lp = len(prefix)
            if lp == 0 or bits[mod_len - lp :] == prefix:
                cnt += 1
        out[r] = -1 if (cnt & 1) else 1
    return out


def gen_seq(h1: np.ndarray, length: int) -> np.ndarray:
    mask = len(h1) - 1
    seq = np.ones(length, dtype=np.int8)
    for n in range(1, length):
        half = n >> 1
        seq[n] = h1[half & mask] * seq[half] if (n & 1) else seq[half]
    return seq


def lim_val_m1(h1: np.ndarray, r: int) -> int:
    if r % 2 == 0:
        return (int(h1[r // 2]) + int(h1[r // 2 + 16])) // 2
    if r == 9:
        return 1
    if r == 25:
        return -1
    return 0


def main() -> None:
    out_dir = Path(__file__).resolve().parent
    out_png = out_dir / 'correlations_and_discrepancy.png'

    plt.rcParams.update({
        'font.family': 'DejaVu Sans',
        'mathtext.fontset': 'dejavusans',
        'axes.edgecolor': '#334155',
        'axes.linewidth': 0.9,
    })

    navy = '#1B365D'
    teal = '#0F766E'
    gold = '#C58B2B'
    crimson = '#B91C1C'
    purple = '#6D28D9'
    slate = '#475569'
    light_bg = '#F8FAFC'

    n_max = 65536
    h1_w = odd_multiplier_table(WITNESS_A, 5)
    seq_w = gen_seq(h1_w, n_max + 40)

    mut_drop = tuple(v for v in WITNESS_A if v != (1, 0, 1, 0, 0, 1))
    mut_add = WITNESS_A + ((1, 0, 0, 0, 0, 1),)
    seq_drop = gen_seq(odd_multiplier_table(mut_drop, 5), n_max + 40)
    seq_add = gen_seq(odd_multiplier_table(mut_add, 5), n_max + 40)
    seq_tm = gen_seq(odd_multiplier_table(((1,),), 1), n_max + 40)

    # Non-dyadic log-spaced grid so we never cherry-pick exact dyadic zeros
    ns = np.unique(np.geomspace(100, 60000, 55).astype(int))
    ns = np.array([n if (n & (n - 1)) != 0 else n + 13 for n in ns])

    def max_corr_curve(seq: np.ndarray) -> np.ndarray:
        # Compute cumulative sums for lags 1..32 efficiently with numpy
        csums = np.empty((32, n_max + 1), dtype=np.int32)
        csums[:, 0] = 0
        for m in range(1, 33):
            prod = seq[:n_max].astype(np.int32) * seq[m : n_max + m].astype(np.int32)
            csums[m - 1, 1:] = np.cumsum(prod)
        vals = np.max(np.abs(csums[:, ns]), axis=0) / ns
        return vals

    c_w = max_corr_curve(seq_w)
    c_drop = max_corr_curve(seq_drop)
    c_add = max_corr_curve(seq_add)
    c_tm = max_corr_curve(seq_tm)

    fig, (ax_a, ax_b) = plt.subplots(
        1, 2, figsize=(11.4, 3.75), dpi=300, facecolor='white',
        gridspec_kw=dict(width_ratios=[1.0, 1.12], wspace=0.23, left=0.068, right=0.988, top=0.86, bottom=0.155),
    )

    # --- Panel A: Empirical max correlation across non-dyadic N ---
    ax_a.set_facecolor(light_bg)
    ax_a.set_title(
        r'A. Non-Dyadic Correlation Decay $\max_{1 \leq m \leq 32} |\gamma_N(m)|$',
        fontsize=8.9, fontweight='bold', color=navy, loc='left', pad=11,
    )
    ax_a.loglog(ns, c_tm, color=slate, lw=1.6, ls=':', label=r'Thue–Morse $\{1\}$ (plateau $1/3$)')
    ax_a.loglog(ns, c_drop, color=gold, lw=1.7, ls='-.', label=r'$\mathcal{A}^* \setminus \{101001\}$ (plateau $1/16$ at $m=8$)')
    ax_a.loglog(ns, c_add, color=crimson, lw=1.7, ls='--', label=r'$\mathcal{A}^* \cup \{100001\}$ (plateau $13/512$ at $m=2$)')
    ax_a.loglog(ns, c_w, color=teal, lw=2.1, label=r'Witness $\mathcal{A}^*$ (decays to $0$)')

    # Reference 1/sqrt(N) slope placed cleanly to the right of the legend box
    ref_n = np.array([6200.0, 56000.0])
    ax_a.loglog(ref_n, 0.12 / np.sqrt(ref_n), color='#94A3B8', lw=1.05, ls='--', alpha=0.85)
    ax_a.text(21000, 0.00056, r'ref. slope $N^{-1/2}$', fontsize=7.6, color='#64748B',
              rotation=-20, ha='center', va='center')

    ax_a.set_xlim(90, 72000)
    ax_a.set_ylim(1.4e-4, 0.72)
    ax_a.set_xlabel(r'Non-dyadic prefix length $N$', fontsize=8.6, color='#1E293B')
    ax_a.set_ylabel(r'Max empirical correlation ($1 \leq m \leq 32$)', fontsize=8.6, color='#1E293B')
    ax_a.tick_params(labelsize=8.0)
    ax_a.grid(True, which='major', ls='--', lw=0.45, color='#CBD5E1', alpha=0.85)
    ax_a.legend(loc='lower left', fontsize=8.0, frameon=True, facecolor='white',
                edgecolor='#CBD5E1', framealpha=0.96)

    # --- Panel B: Exact lag-1 discrepancy |E_1(r, N)| by carry depth ---
    ax_b.set_facecolor(light_bg)
    ax_b.set_title(
        r'B. Lag-$1$ Residue Discrepancy $|E_1(r, N)|$ vs. Carry Depth',
        fontsize=8.9, fontweight='bold', color=navy, loc='left', pad=11,
    )

    n_blocks = 2048
    ks = np.arange(1, n_blocks + 1)

    def running_max_err(r: int) -> np.ndarray:
        idx = 32 * np.arange(n_blocks) + r
        terms = seq_w[idx].astype(np.int32) * seq_w[idx + 1].astype(np.int32)
        cs = np.cumsum(terms)
        v1 = lim_val_m1(h1_w, r)
        err = np.abs(cs - ks * v1)
        return np.maximum.accumulate(err)

    e_even = np.maximum.reduce([running_max_err(r) for r in range(0, 32, 2)])
    e_mod4 = np.maximum.reduce([running_max_err(r) for r in range(1, 32, 4)])
    assert np.array_equal(e_even, e_mod4), 'Depth 0 (even) and depth 1 (1 mod 4) running maxima must coincide'
    e_mod8 = np.maximum.reduce([running_max_err(r) for r in range(3, 32, 8)])
    e_mod16 = np.maximum.reduce([running_max_err(r) for r in range(7, 32, 16)])
    e_15 = running_max_err(15)
    e_31 = running_max_err(31)

    ax_b.plot(ks, np.sqrt(ks), color=slate, lw=1.35, ls=':', label=r'Ref. $\sqrt{N}$ ($|E_1(31,N)| \leq \sqrt{N}$)')
    ax_b.plot(ks, e_31, color=crimson, lw=2.1, label=r'Self-loop $r{=}31$ (max $12$)')
    ax_b.plot(ks, e_15, color=purple, lw=1.7, label=r'D4 $r{=}15$ (cap $62$, max $4$)')
    ax_b.plot(ks, e_mod16, color=gold, lw=1.55, label=r'D3 $7\,(16)$ (cap $30$, max $3$)')
    ax_b.plot(ks, e_mod8, color=teal, lw=1.5, label=r'D2 $3\,(8)$ (cap $14$, max $2$)')
    ax_b.plot(ks, e_even, color=navy, lw=1.45, ls='--', label=r'D0–1 even/$1\,(4)$ (max $1$)')

    ax_b.set_yscale('log', base=2)
    ax_b.set_xlim(1, n_blocks)
    ax_b.set_ylim(0.75, 130)
    ax_b.set_yticks([1, 2, 4, 8, 16, 32, 64])
    ax_b.set_yticklabels(['1', '2', '4', '8', '16', '32', '64'])
    ax_b.yaxis.set_minor_formatter(plt.NullFormatter())
    ax_b.set_xlabel(r'Number of mod-$32$ blocks $N$ (covering $n < 32N$)', fontsize=8.6, color='#1E293B')
    ax_b.set_ylabel(r'Running max discrepancy (log$_2$ scale)', fontsize=8.6, color='#1E293B')
    ax_b.tick_params(labelsize=8.0)
    ax_b.grid(True, which='major', ls='--', lw=0.45, color='#CBD5E1', alpha=0.85)
    ax_b.legend(loc='upper center', ncol=3, fontsize=6.5, columnspacing=0.55, handlelength=1.35,
                handletextpad=0.32, labelspacing=0.32, borderpad=0.34, frameon=True,
                facecolor='white', edgecolor='#CBD5E1', framealpha=0.96)

    fig.savefig(out_png, dpi=300, facecolor='white')
    plt.close(fig)
    print(f'Wrote {out_png}')


if __name__ == '__main__':
    main()
