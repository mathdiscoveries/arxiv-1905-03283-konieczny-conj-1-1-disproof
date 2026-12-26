#!/usr/bin/env python3
"""Generate clean planar, zero-crossing Lean dependency DAG of C1-C10 for the Konieczny Conjecture 1.1 disproof."""

from __future__ import annotations

# Standard Library
from pathlib import Path

# Third Party
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch


def main() -> None:
    out_dir = Path(__file__).resolve().parent
    out_png = out_dir / 'proof_architecture.png'

    plt.rcParams.update({
        'font.family': 'DejaVu Sans',
        'mathtext.fontset': 'dejavusans',
    })

    fig, ax = plt.subplots(figsize=(11.4, 4.75), dpi=300, facecolor='white')
    ax.set_xlim(0, 11.4)
    ax.set_ylim(0, 5.05)
    ax.axis('off')

    navy = '#1B365D'
    teal = '#0F766E'
    gold = '#C58B2B'
    crimson = '#B91C1C'
    slate = '#475569'

    headers = [
        (1.22, '1. Witness Set'),
        (4.10, '2. Recurrences & Length'),
        (7.10, '3. Residue-Class Limits'),
        (9.95, '4. Main Refutation'),
    ]
    for cx, lbl in headers:
        ax.text(cx, 4.82, lbl, fontsize=8.8, fontweight='bold', color=navy,
                ha='center', va='center')

    # Strictly planar, zero-crossing layout matching KoniecznyDisproof/Basic.lean:
    # Col 1: C1 (top), C2 (mid), C4 (bot)
    # Col 2: C5 (top), C6 (mid), C3 (bot-mid, feeds C6 upward and C10 rightward)
    # Col 3: C7 (top), C8 (mid)
    # Col 4: C9 (top), C10 (bot)
    nodes = {
        'C1': (0.12, 3.68, 2.20, 0.84, '#EFF6FF', navy,
               'C1: Cardinality 12',
               [r'$|\mathcal{A}^*| = 12$ ($8$ len-$5$, $4$ len-$6$)']),
        'C2': (0.12, 2.22, 2.20, 0.92, '#EFF6FF', navy,
               'C2: Endpoints in 1',
               [r'Every $v \in \mathcal{A}^*$ is binary,',
                r'beginning and ending with $1$']),
        'C4': (0.12, 0.42, 2.20, 0.88, '#EFF6FF', navy,
               'C4: Incomplete Length-6',
               [r'Omits $12$ of $16$ words in $1\{0,1\}^4 1$',
                r'(in particular $100001 \notin \mathcal{A}^*$)']),

        'C5': (2.92, 3.62, 2.38, 0.92, '#FEF3C7', gold,
               'C5: Even Dilation',
               [r'$a(2n) = a(n)$ for all $n \in \mathbb{N}$',
                r'(trailing $0$ adds $0$ matches)']),
        'C6': (2.92, 2.22, 2.38, 0.96, '#FEF3C7', gold,
               'C6: Odd-Step Multiplier',
               [r'$a(2n{+}1) = \varepsilon(n)\,a(n)$ ($\forall n$)',
                r'$32$-periodic parity over $5$-bit suffix']),
        'C3': (2.92, 1.00, 2.38, 0.84, '#EFF6FF', navy,
               'C3: Maximum Length 6',
               [r'$\max_{v \in \mathcal{A}^*} |v| = 6$']),

        'C7': (5.88, 3.12, 2.44, 1.42, '#F0FDFA', teal,
               'C7: Residue-Class Limits',
               [r'$\frac{1}{N} S_{m,r}(N) \to v(m, r)$ ($\forall m,\; r < 32$)',
                r'$m=1$: carry caps $2,6,14,30,62,256\sqrt{N}$',
                r'$m \geq 2$: $2$-scale strong induction']),
        'C8': (5.88, 1.78, 2.44, 0.96, '#F0FDFA', teal,
               'C8: Antipodal Sum Zero',
               [r'$\Sigma_{r=0}^{31}\, v(m, r) = 0$ ($\forall m \geq 1$)',
                r'$v(m, r{+}16) = -v(m, r)$ ($m \geq 1, r < 16$)']),

        'C9': (8.76, 2.66, 2.48, 1.24, '#FEF2F2', crimson,
               'C9: Noncorrelation',
               [r'$\gamma_a(m) = \lim_{N\to\infty}\frac{1}{N}\Sigma_{n<N}\,a(n)a(n{+}m) = 0$',
                r'for every integer shift $m \geq 1$']),
        'C10': (8.76, 0.48, 2.48, 1.28, '#FEF2F2', crimson,
                'C10: Conjecture 1.1 False',
                [r'Refutes Konieczny Conj. 1.1',
                 r'(arXiv:1905.03283v3) via $\mathcal{A}^*$',
                 r'(combines C2, C3, C4, and C9)']),
    }

    for _, (x, y, w, h, fc, ec, title, lines) in nodes.items():
        rect = FancyBboxPatch(
            (x, y), w, h,
            boxstyle='round,pad=0.05,rounding_size=0.14',
            facecolor=fc, edgecolor=ec, linewidth=1.35, zorder=3,
        )
        ax.add_patch(rect)
        ax.text(x + w / 2, y + h - 0.24, title, fontsize=8.3, fontweight='bold',
                color=navy, ha='center', va='center', zorder=4)
        body_top = y + h - 0.46
        body_bot = y + 0.14
        n_lines = len(lines)
        for idx, line in enumerate(lines):
            if n_lines == 1:
                ly = 0.5 * (body_top + body_bot)
            else:
                ly = body_top - idx * (body_top - body_bot) / (n_lines - 1)
            ax.text(x + w / 2, ly, line, fontsize=7.3, color='#1E293B',
                    ha='center', va='center', zorder=4)

    def arrow(p0: tuple[float, float], p1: tuple[float, float]) -> None:
        ax.annotate('', xy=p1, xytext=p0,
                    arrowprops=dict(arrowstyle='->', color=slate, lw=1.15),
                    zorder=2)

    def poly_arrow(pts: list[tuple[float, float]]) -> None:
        if len(pts) >= 2:
            ax.plot([p[0] for p in pts[:-1]], [p[1] for p in pts[:-1]],
                    color=slate, lw=1.15, zorder=2, solid_joinstyle='round')
        ax.annotate('', xy=pts[-1], xytext=pts[-2],
                    arrowprops=dict(arrowstyle='->', color=slate, lw=1.15),
                    zorder=2)

    # C2 -> C5, C6
    poly_arrow([(2.36, 2.94), (2.62, 2.94), (2.62, 4.08), (2.88, 4.08)])
    arrow((2.36, 2.70), (2.88, 2.70))

    # C3 -> C6 (straight UP inside Col 2)
    arrow((4.11, 1.88), (4.11, 2.18))

    # C5, C6 -> C7
    arrow((5.34, 4.08), (5.84, 4.08))
    poly_arrow([(5.34, 2.70), (5.60, 2.70), (5.60, 3.56), (5.84, 3.56)])

    # C7, C8 -> C9
    poly_arrow([(8.36, 3.56), (8.56, 3.56), (8.56, 3.46), (8.72, 3.46)])
    poly_arrow([(8.36, 2.26), (8.56, 2.26), (8.56, 3.04), (8.72, 3.04)])

    # C9 -> C10 (straight DOWN inside Col 4)
    arrow((10.00, 2.62), (10.00, 1.80))

    # Zero-crossing bottom lanes into C10:
    # C3 -> C10 (y = 1.38, directly rightward into upper side of C10)
    arrow((5.34, 1.38), (8.72, 1.38))
    # C2 -> C10 (drops down at x = 2.62 BELOW C3 to y = 0.80, then straight to C10)
    poly_arrow([(2.36, 2.40), (2.62, 2.40), (2.62, 0.80), (8.72, 0.80)])
    # C4 -> C10 (y = 0.62, lowest lane straight rightward to C10)
    poly_arrow([(2.36, 0.62), (8.72, 0.62)])

    ax.text(5.70, 0.14,
            'Lean 4.35.0 + Mathlib v4.35.0  |  3 main theorems + 7 supporting statements (10/10 unconditional)  |  '
            '0 sorry (Solution/lib)  |  38 Sanity checks',
            fontsize=7.3, color=slate, ha='center', va='center', style='italic')

    plt.subplots_adjust(left=0.01, right=0.99, top=0.98, bottom=0.02)
    fig.savefig(out_png, dpi=300, facecolor='white')
    plt.close(fig)
    print(f'Wrote {out_png}')


if __name__ == '__main__':
    main()
