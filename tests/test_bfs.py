"""Focused tests for the deterministic Blocks World BFS planner."""

import pytest

from environment import Action, State, simulate
from planners.bfs_planner import BFSPlanner, solve
from planners.result import PlanningResult


def two_block_states() -> tuple[State, State]:
    return (
        State({"A": State.TABLE, "B": State.TABLE}),
        State({"A": "B", "B": State.TABLE}),
    )


def test_two_block_solution_is_expected_plan() -> None:
    initial, goal = two_block_states()
    result = BFSPlanner().solve(initial, goal)

    assert isinstance(result, PlanningResult)
    assert result.success is True
    assert result.plan == [Action("PICKUP", "A"), Action("STACK", "A", "B")]


def test_already_goal_returns_empty_plan() -> None:
    initial, goal = two_block_states()
    result = BFSPlanner().solve(goal, goal)

    assert result.success is True
    assert result.plan == []
    assert result.explored_states == 0


def test_bfs_returns_known_shortest_plan_length() -> None:
    initial = State({"A": "B", "B": State.TABLE})
    goal = State({"A": State.TABLE, "B": "A"})

    result = solve(initial, goal)

    assert result.success is True
    assert len(result.plan) == 4


def test_returned_plan_is_strictly_valid_and_reaches_complete_goal() -> None:
    initial, goal = two_block_states()
    result = solve(initial, goal)

    simulation = simulate(initial, result.plan, goal, strict=True)
    assert simulation.success is True
    assert simulation.invalid_actions == []
    assert simulation.final_state.key() == goal.key()


def test_output_is_deterministic() -> None:
    initial, goal = two_block_states()

    first = solve(initial, goal)
    second = solve(initial, goal)

    assert first.plan == second.plan
    assert first.explored_states == second.explored_states


def test_exploration_limit_reports_failure_without_partial_plan() -> None:
    initial = State({"A": State.TABLE, "B": State.TABLE, "C": State.TABLE})
    goal = State({"A": "B", "B": "C", "C": State.TABLE})

    result = BFSPlanner(max_explored_states=1).solve(initial, goal)

    assert result.success is False
    assert result.plan == []
    assert result.explored_states == 1


@pytest.mark.parametrize("bad_initial, bad_goal", [(None, None), ("state", "state")])
def test_invalid_state_inputs_raise_type_error(bad_initial, bad_goal) -> None:
    with pytest.raises(TypeError):
        solve(bad_initial, bad_goal)  # type: ignore[arg-type]


def test_mismatched_block_sets_raise_value_error() -> None:
    initial = State({"A": State.TABLE})
    goal = State({"B": State.TABLE})

    with pytest.raises(ValueError):
        solve(initial, goal)


def test_empty_states_are_rejected() -> None:
    with pytest.raises(ValueError):
        solve(State({}), State({}))


def test_invalid_exploration_limits_are_rejected() -> None:
    with pytest.raises(ValueError):
        BFSPlanner(0)
    with pytest.raises(TypeError):
        BFSPlanner(True)  # type: ignore[arg-type]


def test_inputs_are_not_mutated() -> None:
    initial, goal = two_block_states()
    initial_key = initial.key()
    goal_key = goal.key()

    result = solve(initial, goal)

    assert result.success is True
    assert initial.key() == initial_key
    assert goal.key() == goal_key


def test_visited_states_terminate_reversible_search() -> None:
    initial = State({"A": "B", "B": State.TABLE})
    goal = State({"A": State.TABLE, "B": "A"})

    result = BFSPlanner(max_explored_states=100).solve(initial, goal)

    assert result.success is True
    assert result.explored_states < 100
