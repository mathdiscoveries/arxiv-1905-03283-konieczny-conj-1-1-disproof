#!/usr/bin/env python3
"""Generate Page-1 panoramic hero banner (3.7:1) for the Konieczny Conjecture 1.1 disproof."""

from __future__ import annotations

# Standard Library
from pathlib import Path

# Third Party
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
import numpy as np


def eps_bit_val(r: int) -> int:
    x = r % 32
    return ((x // 8) % 2 + ((x // 16) % 2) * ((x // 4) % 2) * (1 - (x // 2) % 2)) % 2


def eps_int(r: int) -> int:
    return -1 if eps_bit_val(r) == 1 else 1


def lim_val_int(m: int, r: int) -> int:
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


def main() -> None:
    out_dir = Path(__file__).resolve().parent
    out_png = out_dir / 'hero_konieczny_banner.png'

    plt.rcParams.update({
        'font.family': 'DejaVu Sans',
        'mathtext.fontset': 'dejavusans',
        'axes.edgecolor': '#334155',
        'axes.linewidth': 0.85,
    })

    # 3.7:1 aspect ratio (11.1 x 3.0 in at 300 DPI)
    fig = plt.figure(figsize=(11.1, 3.0), dpi=300, facecolor='white')
    gs = fig.add_gridspec(
        1, 3, width_ratios=[1.05, 1.32, 1.13], wspace=0.25,
        left=0.052, right=0.988, top=0.84, bottom=0.18,
    )

    navy = '#1B365D'
    teal = '#0F766E'
    gold = '#C58B2B'
    crimson = '#B91C1C'
    slate = '#475569'
    light_bg = '#F8FAFC'

    # --- Panel A: 4x4 grid of 1{0,1}^4 1 showing 4/16 included vs 12/16 omitted ---
    ax_a = fig.add_subplot(gs[0, 0])
    ax_a.set_facecolor('white')
    ax_a.set_title(
        r'A. Length-6 Slice $1\{0,1\}^4 1$ (4 of 16 Included)',
        fontsize=8.2, fontweight='bold', color=navy, loc='left', pad=6,
    )

    included = {'101001', '101011', '111001', '111011'}
    row_labels = ['00', '01', '10', '11']  # (b3, b2) -> prefix 1 b3 b2
    col_labels = ['00', '01', '10', '11']  # (b1, b0) -> suffix b1 b0 1
    # Map rows by (b2, b1) so the 1{0,1}10{0,1}1 block sits as a crisp row!
    # Wait: word = 1 b3 b2 b1 b0 1, included iff (b2, b1) = (1, 0)!
    # Put (b2, b1) on rows (4 choices) and (b3, b0) on columns (4 choices):
    row_pairs = [('0', '0'), ('0', '1'), ('1', '0'), ('1', '1')]
    col_pairs = [('0', '0'), ('0', '1'), ('1', '0'), ('1', '1')]

    ax_a.set_xlim(0, 4)
    ax_a.set_ylim(0, 4)
    for r_idx, (b2, b1) in enumerate(row_pairs):
        y = 3 - r_idx
        for c_idx, (b3, b0) in enumerate(col_pairs):
            word = f'1{b3}{b2}{b1}{b0}1'
            is_in = word in included
            is_ex = word == '100001'
            if is_in:
                fc, ec, tc, fw = '#CCFBF1', teal, '#0F5132', 'bold'
            elif is_ex:
                fc, ec, tc, fw = '#FEE2E2', crimson, crimson, 'bold'
            else:
                fc, ec, tc, fw = '#F1F5F9', '#CBD5E1', '#64748B', 'normal'
            rect = Rectangle((c_idx + 0.05, y + 0.07), 0.90, 0.86,
                             facecolor=fc, edgecolor=ec, linewidth=1.15 if (is_in or is_ex) else 0.7)
            ax_a.add_patch(rect)
            ax_a.text(c_idx + 0.5, y + 0.50, word, fontsize=6.4, fontweight=fw,
                      color=tc, ha='center', va='center', family='monospace')

    ax_a.set_xticks([0.5, 1.5, 2.5, 3.5])
    ax_a.set_xticklabels([f'{a},{b}' for a, b in col_pairs], fontsize=6.8)
    ax_a.set_yticks([3.5, 2.5, 1.5, 0.5])
    ax_a.set_yticklabels([f'{a}{b}' for a, b in row_pairs], fontsize=6.8)
    ax_a.set_xlabel(r'Free bits $(b_3, b_0)$ in $1 b_3 b_2 b_1 b_0 1$', fontsize=7.3, color='#1E293B')
    ax_a.set_ylabel(r'Middle $(b_2 b_1)$', fontsize=7.3, color='#1E293B')
    ax_a.tick_params(length=0)
    for spine in ax_a.spines.values():
        spine.set_visible(False)
    ax_a.text(2.0, -0.78, r'Plus full length-5 core $1\{0,1\}^3 1$ (8 words) $\Rightarrow |\mathcal{A}^*|=12$',
              fontsize=6.3, color=slate, ha='center', va='center', clip_on=False)

    # --- Panel B: Antipodal residue-class limits v(1, r) and v(3, r) ---
    ax_b = fig.add_subplot(gs[0, 1])
    ax_b.set_facecolor(light_bg)
    ax_b.set_title(
        r'B. Residue Limits $v(m,r)$: $v(m,r{+}16) = -v(m,r)$ ($m \geq 1, r < 16$)',
        fontsize=7.6, fontweight='bold', color=navy, loc='left', pad=6,
    )

    rs = np.arange(32)
    v1 = np.array([lim_val_int(1, int(r)) for r in rs])
    v3 = np.array([lim_val_int(3, int(r)) for r in rs])

    # Shade halves r in 0..15 and r in 16..31
    ax_b.axvspan(-0.5, 15.5, color='#EFF6FF', alpha=0.55, zorder=0)
    ax_b.axvspan(15.5, 31.5, color='#FEF2F2', alpha=0.45, zorder=0)
    ax_b.axvline(15.5, color=slate, lw=0.9, ls='--', zorder=2)
    ax_b.axhline(0.0, color='#334155', lw=0.8, zorder=2)

    colors_v1 = [teal if v > 0 else (crimson if v < 0 else '#94A3B8') for v in v1]
    ax_b.bar(rs - 0.16, v1, width=0.52, color=colors_v1, edgecolor='none', zorder=3,
             label=r'$v(1, r)$ ($7$ at $+1$, $7$ at $-1$)')
    nz3 = rs[v3 != 0]
    ax_b.bar(nz3 + 0.22, v3[nz3], width=0.46, color=gold, edgecolor='#92400E', lw=0.6, zorder=4,
             label=r'$v(3, r)$ ($r{=}8: +1$, $r{=}24: -1$)')

    ax_b.text(7.5, 1.24, r'$r \in \{0,\dots,15\}$: $+1$ terms', fontsize=6.5,
              color=teal, fontweight='bold', ha='center', va='center')
    ax_b.text(23.5, 1.24, r'$r \in \{16,\dots,31\}$: $-1$ terms', fontsize=6.5,
              color=crimson, fontweight='bold', ha='center', va='center')
    ax_b.text(16.0, -1.27, r'All $m=2$ and $m \geq 4$ limits vanish identically: $v(m, r) \equiv 0$',
              fontsize=6.3, color=slate, ha='center', va='center', zorder=5,
              bbox=dict(facecolor='white', edgecolor='none', alpha=0.92, pad=1.4))

    ax_b.set_xlim(-0.8, 31.8)
    ax_b.set_ylim(-1.42, 1.42)
    ax_b.set_xticks([0, 4, 8, 12, 16, 20, 24, 28, 31])
    ax_b.set_yticks([-1, 0, 1])
    ax_b.set_xlabel(r'Residue class $r\;(\mathrm{mod}\;32)$', fontsize=7.4, color='#1E293B')
    ax_b.set_ylabel(r'Exact limit $v(m, r)$', fontsize=7.4, color='#1E293B')
    ax_b.tick_params(labelsize=6.8)
    ax_b.grid(True, axis='y', ls=':', lw=0.5, color='#CBD5E1')
    ax_b.legend(loc='lower left', fontsize=5.9, frameon=True, facecolor='white',
                edgecolor='#CBD5E1', framealpha=0.95, bbox_to_anchor=(0.01, 0.08))

    # --- Panel C: 4-Stage Pure-Kernel Proof Chain ---
    ax_c = fig.add_subplot(gs[0, 2])
    ax_c.set_xlim(0, 10)
    ax_c.set_ylim(0, 10)
    ax_c.axis('off')
    ax_c.set_title(
        'C. Proof Chain (10/10 Pure-Kernel Lean 4)',
        fontsize=8.2, fontweight='bold', color=navy, loc='left', pad=6,
    )

    steps = [
        (7.75, 1.95, '#EFF6FF', navy,
         r'1. Explicit Witness $\mathcal{A}^*$ (C1–C4)',
         r'$|\mathcal{A}^*|=12$, $\ell=6$, $100001 \notin \mathcal{A}^*$, all $1\cdots 1$'),
        (5.25, 1.95, '#FEF3C7', gold,
         r'2. Binary Recurrences (C5–C6)',
         r'$a(2n)=a(n)$, $a(2n{+}1)=\varepsilon(n)a(n)$ (period $32$)'),
        (2.75, 1.95, '#F0FDFA', teal,
         r'3. Exact Residue Limits (C7–C8)',
         r'$|E_1(r,N)|\leq 256\sqrt{N}{+}62$; strong induction $\forall m \geq 2$'),
        (0.25, 1.95, '#FEF2F2', crimson,
         r'4. Refutation of Conjecture 1.1 (C9–C10)',
         r'$\Sigma_{r<32}\,v(m,r)=0 \Rightarrow \gamma_a(m)=0\;\forall m\geq 1$'),
    ]
    for y, h, fc, ec, title, desc in steps:
        rect = FancyBboxPatch(
            (0.10, y), 9.8, h,
            boxstyle='round,pad=0.07,rounding_size=0.25',
            facecolor=fc, edgecolor=ec, linewidth=1.2,
        )
        ax_c.add_patch(rect)
        ax_c.text(0.35, y + h - 0.52, title, fontsize=6.9, fontweight='bold',
                  color=navy, va='center', ha='left')
        ax_c.text(0.35, y + 0.56, desc, fontsize=6.4, color='#1E293B',
                  va='center', ha='left')

    for y_top in (7.70, 5.20, 2.70):
        ax_c.annotate('', xy=(5.0, y_top - 0.44), xytext=(5.0, y_top),
                      arrowprops=dict(arrowstyle='->', color=slate, lw=1.2))

    fig.savefig(out_png, dpi=300, facecolor='white')
    plt.close(fig)
    print(f'Wrote {out_png}')


if __name__ == '__main__':
    main()
