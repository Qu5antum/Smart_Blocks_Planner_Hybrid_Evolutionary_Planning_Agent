"""2D Matplotlib rendering for Blocks World states and performance charts.

Uses Matplotlib's object-oriented ``Figure`` API directly (no global pyplot
state) so figures are safe for Streamlit reruns and headless unit tests.
"""

from __future__ import annotations

from typing import Mapping, Sequence

import numpy as np
from matplotlib.figure import Figure
from matplotlib.patches import FancyBboxPatch, Rectangle

from environment import State
from experiments.metrics import AggregateMetrics

BLOCK_COLORS: dict[str, str] = {
    "A": "#3B82F6",  # Blue
    "B": "#10B981",  # Emerald
    "C": "#F59E0B",  # Amber
    "D": "#EF4444",  # Red
    "E": "#8B5CF6",  # Violet
}
_FALLBACK_COLORS: tuple[str, ...] = (
    "#06B6D4",
    "#EC4899",
    "#84CC16",
    "#F97316",
    "#6366F1",
)

ALGORITHM_COLORS: dict[str, str] = {
    "BFS": "#2563EB",
    "Genetic Algorithm": "#DC2626",
    "Hybrid Genetic Algorithm": "#059669",
}
ALGORITHM_LABELS: dict[str, str] = {
    "BFS": "BFS",
    "Genetic Algorithm": "Genetik Algoritma",
    "Hybrid Genetic Algorithm": "Hibrit Genetik Algoritma",
}


def _color_for_block(block: str) -> str:
    if block in BLOCK_COLORS:
        return BLOCK_COLORS[block]
    idx = sum(ord(ch) for ch in block) % len(_FALLBACK_COLORS)
    return _FALLBACK_COLORS[idx]


def extract_stacks(state: State) -> tuple[list[list[str]], str | None]:
    """Convert ``state.blocks`` into ordered table stacks and an optional held block.

    Each stack is ordered from bottom (resting on ``TABLE``) to top (clear).
    Stacks are sorted alphabetically by their bottom block so the horizontal
    layout stays deterministic across steps.
    """
    child_of: dict[str, str] = {}
    bases: list[str] = []

    for block, support in state.blocks.items():
        if support == State.TABLE:
            bases.append(block)
        elif support != State.HAND:
            child_of[support] = block

    bases.sort()
    stacks: list[list[str]] = []
    for base in bases:
        stack = [base]
        current = base
        while current in child_of:
            current = child_of[current]
            stack.append(current)
        stacks.append(stack)

    return stacks, state.held_block()


def render_state(
    state: State,
    title: str = "",
    *,
    highlight_block: str | None = None,
    figsize: tuple[float, float] = (4.2, 3.8),
) -> Figure:
    """Render a Blocks World ``State`` as a 2D Matplotlib ``Figure``."""
    stacks, held = extract_stacks(state)
    total_blocks = max(len(state.blocks), 1)
    num_cols = max(len(stacks), 1)
    max_stack_height = max((len(s) for s in stacks), default=0)

    fig = Figure(figsize=figsize, dpi=110)
    ax = fig.add_subplot(111)
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#F8FAFC")

    block_w = 0.72
    block_h = 0.68
    col_spacing = 1.2
    table_y = 0.0
    table_h = 0.24

    total_width = max(num_cols * col_spacing + 0.8, 3.6)
    x_center_offset = (total_width - (num_cols - 1) * col_spacing) / 2.0

    # Draw the TABLE surface
    table_patch = Rectangle(
        (0.2, table_y - table_h),
        total_width - 0.4,
        table_h,
        facecolor="#334155",
        edgecolor="#1E293B",
        linewidth=1.5,
        zorder=2,
    )
    ax.add_patch(table_patch)
    ax.text(
        total_width / 2.0,
        table_y - table_h / 2.0,
        "MASA",
        color="#F8FAFC",
        fontsize=9,
        fontweight="bold",
        ha="center",
        va="center",
        zorder=3,
    )

    # Draw each stack from bottom to top
    for col_idx, stack in enumerate(stacks):
        cx = x_center_offset + col_idx * col_spacing
        for level, block in enumerate(stack):
            by = table_y + level * (block_h + 0.04) + 0.03
            is_hl = block == highlight_block
            patch = FancyBboxPatch(
                (cx - block_w / 2.0, by),
                block_w,
                block_h,
                boxstyle="round,pad=0.02,rounding_size=0.08",
                facecolor=_color_for_block(block),
                edgecolor="#FACC15" if is_hl else "#0F172A",
                linewidth=3.0 if is_hl else 1.4,
                zorder=4,
            )
            ax.add_patch(patch)
            ax.text(
                cx,
                by + block_h / 2.0,
                block,
                color="#FFFFFF",
                fontsize=12,
                fontweight="bold",
                ha="center",
                va="center",
                zorder=5,
            )

    # Reserve vertical space for stacks + robot gripper area at top
    top_stack_y = max(max_stack_height, min(total_blocks, 3)) * (block_h + 0.04)
    gripper_y = top_stack_y + 1.05

    # Draw robot gripper at top center (holding a block if state.held_block() is set)
    mid_x = total_width / 2.0
    ax.plot(
        [mid_x, mid_x],
        [gripper_y + 0.35, gripper_y + 0.85],
        color="#475569",
        linewidth=3.0,
        zorder=3,
    )
    ax.plot(
        [mid_x - 0.32, mid_x + 0.32],
        [gripper_y + 0.35, gripper_y + 0.35],
        color="#475569",
        linewidth=3.0,
        zorder=3,
    )

    if held is not None:
        held_y = gripper_y - block_h + 0.25
        # Gripper claws around held block
        ax.plot(
            [mid_x - 0.38, mid_x - 0.38],
            [held_y + 0.15, gripper_y + 0.35],
            color="#475569",
            linewidth=2.5,
            zorder=3,
        )
        ax.plot(
            [mid_x + 0.38, mid_x + 0.38],
            [held_y + 0.15, gripper_y + 0.35],
            color="#475569",
            linewidth=2.5,
            zorder=3,
        )
        is_hl = held == highlight_block
        held_patch = FancyBboxPatch(
            (mid_x - block_w / 2.0, held_y),
            block_w,
            block_h,
            boxstyle="round,pad=0.02,rounding_size=0.08",
            facecolor=_color_for_block(held),
            edgecolor="#FACC15" if is_hl else "#0F172A",
            linewidth=3.0 if is_hl else 1.4,
            zorder=4,
        )
        ax.add_patch(held_patch)
        ax.text(
            mid_x,
            held_y + block_h / 2.0,
            held,
            color="#FFFFFF",
            fontsize=12,
            fontweight="bold",
            ha="center",
            va="center",
            zorder=5,
        )
        ax.text(
            mid_x,
            gripper_y + 0.92,
            f"EL: {held}",
            color="#0F172A",
            fontsize=8.5,
            fontweight="bold",
            ha="center",
            va="bottom",
        )
    else:
        ax.text(
            mid_x,
            gripper_y + 0.92,
            "EL: BOŞ",
            color="#64748B",
            fontsize=8.5,
            ha="center",
            va="bottom",
        )

    ax.set_xlim(0.0, total_width)
    ax.set_ylim(-table_h - 0.2, gripper_y + 1.25)
    ax.set_aspect("equal", adjustable="box")
    ax.axis("off")

    if title:
        ax.set_title(title, fontsize=11, fontweight="bold", color="#0F172A", pad=8)

    fig.tight_layout()
    return fig


def plot_fitness_history(
    histories: Mapping[str, Sequence[float]],
    title: str = "Nesiller Boyunca En İyi Fitness",
    figsize: tuple[float, float] = (6.4, 3.4),
) -> Figure:
    """Plot best fitness curves over generations for one or more planners."""
    fig = Figure(figsize=figsize, dpi=110)
    ax = fig.add_subplot(111)
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#F8FAFC")

    plotted = False
    for label, values in histories.items():
        if not values:
            continue
        generations = np.arange(1, len(values) + 1)
        color = ALGORITHM_COLORS.get(label)
        ax.plot(
            generations,
            values,
            label=ALGORITHM_LABELS.get(label, label),
            linewidth=2.2,
            color=color,
        )
        plotted = True

    if plotted:
        ax.legend(frameon=True, facecolor="#FFFFFF", edgecolor="#CBD5E1")
    else:
        ax.text(
            0.5,
            0.5,
            "Fitness geçmişi kaydedilmedi (ör. BFS veya boş çalışma).",
            ha="center",
            va="center",
            transform=ax.transAxes,
            color="#64748B",
            fontsize=10,
        )

    ax.set_title(title, fontsize=11, fontweight="bold", color="#0F172A")
    ax.set_xlabel("Nesil", fontsize=9.5, color="#334155")
    ax.set_ylabel("En İyi Fitness", fontsize=9.5, color="#334155")
    ax.grid(True, linestyle="--", alpha=0.45, color="#94A3B8")
    fig.tight_layout()
    return fig


def plot_metric_comparison(
    aggregates: Sequence[AggregateMetrics],
    metric_attr: str,
    ylabel: str,
    title: str,
    *,
    scale: float = 1.0,
    figsize: tuple[float, float] = (6.8, 3.6),
) -> Figure:
    """Create a grouped bar chart comparing algorithms across scenarios."""
    fig = Figure(figsize=figsize, dpi=110)
    ax = fig.add_subplot(111)
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#F8FAFC")

    if not aggregates:
        ax.text(
            0.5,
            0.5,
            "Benchmark verisi mevcut değil.",
            ha="center",
            va="center",
            transform=ax.transAxes,
            color="#64748B",
        )
        ax.set_title(title, fontsize=11, fontweight="bold", color="#0F172A")
        fig.tight_layout()
        return fig

    scenarios = list(dict.fromkeys(a.scenario_name for a in aggregates))
    algorithms = list(dict.fromkeys(a.algorithm for a in aggregates))
    lookup = {(a.scenario_name, a.algorithm): a for a in aggregates}

    x = np.arange(len(scenarios))
    bar_width = 0.78 / max(len(algorithms), 1)

    for idx, algo in enumerate(algorithms):
        values: list[float] = []
        for scenario in scenarios:
            agg = lookup.get((scenario, algo))
            raw = getattr(agg, metric_attr, None) if agg is not None else None
            values.append(float(raw) * scale if raw is not None else 0.0)

        offset = (idx - (len(algorithms) - 1) / 2.0) * bar_width
        bars = ax.bar(
            x + offset,
            values,
            width=bar_width * 0.92,
            label=ALGORITHM_LABELS.get(algo, algo),
            color=ALGORITHM_COLORS.get(algo),
            edgecolor="#0F172A",
            linewidth=0.6,
        )
        for bar, val in zip(bars, values):
            if val > 0:
                ax.text(
                    bar.get_x() + bar.get_width() / 2.0,
                    bar.get_height(),
                    f"{val:.1f}",
                    ha="center",
                    va="bottom",
                    fontsize=8,
                    color="#1E293B",
                )

    short_labels = [s.split("—")[0].strip() if "—" in s else s for s in scenarios]
    ax.set_xticks(x)
    ax.set_xticklabels(short_labels, fontsize=9)
    ax.set_ylabel(ylabel, fontsize=9.5, color="#334155")
    ax.set_title(title, fontsize=11, fontweight="bold", color="#0F172A")
    ax.legend(frameon=True, facecolor="#FFFFFF", edgecolor="#CBD5E1")
    ax.grid(True, axis="y", linestyle="--", alpha=0.45, color="#94A3B8")
    fig.tight_layout()
    return fig
