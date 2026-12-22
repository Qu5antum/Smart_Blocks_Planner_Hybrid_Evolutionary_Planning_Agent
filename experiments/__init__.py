"""Experimental benchmarking and metric aggregation for Smart Blocks Planner."""

from .benchmark import (
    ALGORITHM_BFS,
    ALGORITHM_GA,
    ALGORITHM_HYBRID_GA,
    DEFAULT_SEEDS,
    BenchmarkReport,
    DemoPlanner,
    Scenario,
    build_demo_planners,
    discover_planners,
    get_default_scenarios,
    run_benchmark,
)
from .metrics import (
    AggregateMetrics,
    PlanningResult,
    RunMetrics,
    aggregate_runs,
    evaluate_run,
    summary_rows,
)

__all__ = [
    "ALGORITHM_BFS",
    "ALGORITHM_GA",
    "ALGORITHM_HYBRID_GA",
    "DEFAULT_SEEDS",
    "AggregateMetrics",
    "BenchmarkReport",
    "DemoPlanner",
    "PlanningResult",
    "RunMetrics",
    "Scenario",
    "aggregate_runs",
    "build_demo_planners",
    "discover_planners",
    "evaluate_run",
    "get_default_scenarios",
    "run_benchmark",
    "summary_rows",
]
