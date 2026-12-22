"""2D visualization and Streamlit dashboard components."""

from .renderer import (
    ALGORITHM_COLORS,
    BLOCK_COLORS,
    extract_stacks,
    plot_fitness_history,
    plot_metric_comparison,
    render_state,
)

__all__ = [
    "ALGORITHM_COLORS",
    "BLOCK_COLORS",
    "extract_stacks",
    "plot_fitness_history",
    "plot_metric_comparison",
    "render_state",
]
