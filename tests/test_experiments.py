"""Unit tests for experiments.metrics and experiments.benchmark."""

from __future__ import annotations

import json

import pytest

from environment import Action, State
from experiments import (
    ALGORITHM_BFS,
    ALGORITHM_GA,
    ALGORITHM_HYBRID_GA,
    PlanningResult,
    Scenario,
    aggregate_runs,
    build_demo_planners,
    evaluate_run,
    get_default_scenarios,
    run_benchmark,
    summary_rows,
)


def _two_block_states() -> tuple[State, State]:
    initial = State({"A": State.TABLE, "B": State.TABLE})
    goal = State({"A": "B", "B": State.TABLE})
    return initial, goal


def test_default_scenarios_are_valid_and_cover_three_to_five_blocks() -> None:
    scenarios = get_default_scenarios()
    assert len(scenarios) == 3

    block_counts = [len(s.initial_state.blocks) for s in scenarios]
    assert block_counts == [3, 4, 5]

    for scenario in scenarios:
        assert set(scenario.initial_state.blocks) == set(scenario.goal_state.blocks)
        assert not scenario.initial_state.is_goal(scenario.goal_state)


def test_evaluate_run_verifies_valid_successful_plan() -> None:
    initial, goal = _two_block_states()
    result = PlanningResult(
        success=True,
        plan=[Action("PICKUP", "A"), Action("STACK", "A", "B")],
        execution_time=0.012,
        explored_states=5,
        fitness_history=[20.0, 1036.0],
    )

    metrics = evaluate_run("Easy", ALGORITHM_HYBRID_GA, initial, goal, result, seed=42)

    assert metrics.success is True
    assert metrics.valid_plan is True
    assert metrics.plan_length == 2
    assert metrics.invalid_actions == 0
    assert metrics.generations == 2
    assert metrics.seed == 42
    # Input states must not be mutated
    assert initial.key() == (("A", "TABLE"), ("B", "TABLE"))


def test_evaluate_run_rejects_false_success_and_counts_invalid_actions() -> None:
    initial, goal = _two_block_states()
    # STACK(A, B) is illegal because A is not held yet.
    result = PlanningResult(
        success=True,
        plan=[Action("STACK", "A", "B")],
        execution_time=0.02,
        explored_states=10,
        fitness_history=[-5.0],
    )

    metrics = evaluate_run("Easy", ALGORITHM_GA, initial, goal, result, seed=7)

    assert metrics.success is False
    assert metrics.valid_plan is False
    assert metrics.invalid_actions == 1
    assert metrics.plan_length == 0


def test_aggregate_runs_keeps_failed_runs_in_rates() -> None:
    initial, goal = _two_block_states()
    good = evaluate_run(
        "Easy",
        ALGORITHM_GA,
        initial,
        goal,
        PlanningResult(
            success=True,
            plan=[Action("PICKUP", "A"), Action("STACK", "A", "B")],
            execution_time=0.01,
            explored_states=10,
            fitness_history=[10.0, 1036.0],
        ),
        seed=1,
    )
    bad = evaluate_run(
        "Easy",
        ALGORITHM_GA,
        initial,
        goal,
        PlanningResult(
            success=False,
            plan=[Action("STACK", "A", "B")],
            execution_time=0.03,
            explored_states=20,
            fitness_history=[-5.0, 0.0, 5.0],
        ),
        seed=2,
    )

    aggregates = aggregate_runs([good, bad])
    assert len(aggregates) == 1
    agg = aggregates[0]

    assert agg.total_runs == 2
    assert agg.successful_runs == 1
    assert agg.goal_achievement_rate == pytest.approx(0.5)
    assert agg.valid_plan_rate == pytest.approx(0.5)
    assert agg.avg_execution_time == pytest.approx(0.02)
    assert agg.avg_plan_length == pytest.approx(2.0)
    assert agg.best_plan_length == 2
    assert agg.avg_invalid_actions == pytest.approx(0.5)
    # Forward-filled mean fitness curve across length 2 and length 3
    assert len(agg.mean_fitness_history) == 3
    assert agg.mean_fitness_history[2] == pytest.approx((1036.0 + 5.0) / 2.0)

    rows = summary_rows(aggregates)
    assert rows[0]["Goal Rate (%)"] == 50.0
    assert rows[0]["Valid Plan Rate (%)"] == 50.0


def test_run_benchmark_executes_bfs_once_and_evolutionary_per_seed() -> None:
    initial, goal = _two_block_states()
    scenario = Scenario(
        name="Tiny",
        difficulty="Easy",
        description="Two blocks",
        initial_state=initial,
        goal_state=goal,
    )

    class ExactPlanner:
        def solve(self, init_state: State, target_state: State) -> PlanningResult:
            return PlanningResult(
                success=True,
                plan=[Action("PICKUP", "A"), Action("STACK", "A", "B")],
                execution_time=0.001,
                explored_states=3,
                fitness_history=[],
            )

    planners = {
        ALGORITHM_BFS: lambda seed, params: ExactPlanner(),
        ALGORITHM_HYBRID_GA: build_demo_planners()[ALGORITHM_HYBRID_GA],
    }

    report = run_benchmark([scenario], planners, seeds=[10, 11, 12])

    bfs_runs = [r for r in report.runs if r.algorithm == ALGORITHM_BFS]
    hybrid_runs = [r for r in report.runs if r.algorithm == ALGORITHM_HYBRID_GA]

    assert len(bfs_runs) == 1
    assert bfs_runs[0].success is True
    assert len(hybrid_runs) == 3
    assert [r.seed for r in hybrid_runs] == [10, 11, 12]

    # Report serializes cleanly to JSON
    parsed = json.loads(report.to_json())
    assert parsed["seeds"] == [10, 11, 12]
    assert len(parsed["aggregates"]) == 2
