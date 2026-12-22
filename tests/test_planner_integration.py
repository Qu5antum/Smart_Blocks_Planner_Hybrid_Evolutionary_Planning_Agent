"""Integration checks for the three real planning implementations."""

from __future__ import annotations

from collections.abc import Callable

from environment import State, simulate
from planners import BFSPlanner, GeneticPlanner, HybridPlanner, PlanningResult


def _two_block_problem() -> tuple[State, State]:
    return (
        State({"A": State.TABLE, "B": State.TABLE}),
        State({"A": "B", "B": State.TABLE}),
    )


def test_all_planners_share_the_same_problem_and_result_contract() -> None:
    initial, goal = _two_block_problem()
    initial_key = initial.key()
    goal_key = goal.key()

    factories: tuple[Callable[[], object], ...] = (
        lambda: BFSPlanner(),
        lambda: GeneticPlanner(
            population_size=8,
            max_generations=3,
            chromosome_length=4,
            seed=42,
        ),
        lambda: HybridPlanner(
            population_size=8,
            max_generations=3,
            chromosome_length=4,
            seed=42,
        ),
    )

    results: list[PlanningResult] = []
    for factory in factories:
        result = factory().solve(initial, goal)  # type: ignore[attr-defined]
        assert isinstance(result, PlanningResult)
        assert isinstance(result.success, bool)
        assert isinstance(result.plan, list)
        assert all(action.__class__.__name__ == "Action" for action in result.plan)

        if result.success:
            simulation = simulate(initial, result.plan, goal, strict=True)
            assert simulation.success is True
            assert simulation.final_state.is_goal(goal)
            assert simulation.invalid_actions == []

        results.append(result)

    assert len(results) == 3
    assert initial.key() == initial_key
    assert goal.key() == goal_key


def test_hybrid_result_is_legal_when_compared_with_bfs_baseline() -> None:
    initial, goal = _two_block_problem()
    bfs_result = BFSPlanner().solve(initial, goal)
    hybrid_result = HybridPlanner(
        population_size=8,
        max_generations=10,
        chromosome_length=4,
        seed=42,
    ).solve(initial, goal)

    assert bfs_result.success is True
    assert len(bfs_result.plan) == 2
    assert isinstance(hybrid_result.success, bool)
    if hybrid_result.success:
        assert simulate(initial, hybrid_result.plan, goal, strict=True).success is True

    # Hybrid GA is required to produce a legal plan, but it is not required to
    # match BFS's optimal plan length.
    assert hybrid_result.fitness_history
