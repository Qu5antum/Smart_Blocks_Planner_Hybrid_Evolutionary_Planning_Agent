"""Integration test for real planners through the benchmark API."""

from __future__ import annotations

from experiments import (
    ALGORITHM_BFS,
    ALGORITHM_GA,
    ALGORITHM_HYBRID_GA,
    Scenario,
    discover_planners,
    run_benchmark,
)
from environment import State


def test_real_planners_are_discoverable_and_benchmark_compatible() -> None:
    discovered = discover_planners()

    assert set(discovered) == {
        ALGORITHM_BFS,
        ALGORITHM_GA,
        ALGORITHM_HYBRID_GA,
    }

    scenario = Scenario(
        name="Member 3 integration",
        difficulty="Easy",
        description="Two-block benchmark smoke test",
        initial_state=State({"A": State.TABLE, "B": State.TABLE}),
        goal_state=State({"A": "B", "B": State.TABLE}),
    )
    initial_key = scenario.initial_state.key()
    goal_key = scenario.goal_state.key()

    report = run_benchmark(
        [scenario],
        discovered,
        seeds=[7],
        parameters={
            "population_size": 4,
            "max_generations": 1,
            "chromosome_length": 2,
            "mutation_rate": 0.0,
            "crossover_rate": 0.0,
        },
    )

    # BFS is deterministic and runs once. GA and Hybrid GA run once per seed.
    assert len(report.runs) == 3
    assert {run.algorithm for run in report.runs} == {
        ALGORITHM_BFS,
        ALGORITHM_GA,
        ALGORITHM_HYBRID_GA,
    }
    assert all(run.execution_time >= 0.0 for run in report.runs)
    assert all(run.plan_length >= 0 for run in report.runs)
    assert len(report.aggregates) == 3
    assert report.parameters["bfs_solvability_verified"] is True
    assert report.parameters["verified_scenarios"] == [scenario.name]
    assert scenario.initial_state.key() == initial_key
    assert scenario.goal_state.key() == goal_key
