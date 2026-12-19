import pytest

from environment import (
    Action,
    InvalidActionError,
    SimulationResult,
    State,
    simulate,
)


def test_simulate_executes_a_complete_plan_and_checks_goal() -> None:
    initial = State({"A": "TABLE", "B": "TABLE"})
    goal = State({"A": "B", "B": "TABLE"})
    actions = [Action("PICKUP", "A"), Action("STACK", "A", "B")]

    result = simulate(initial, actions, goal)

    assert isinstance(result, SimulationResult)
    assert result.final_state.is_goal(goal)
    assert result.success
    assert result.executed_actions == actions
    assert result.invalid_actions == []
    assert initial.blocks == {"A": "TABLE", "B": "TABLE"}


def test_simulate_strict_mode_rejects_the_first_illegal_action() -> None:
    initial = State({"A": "B", "B": "TABLE"})
    actions = [Action("PICKUP", "B")]

    with pytest.raises(InvalidActionError):
        simulate(initial, actions, strict=True)

    assert initial.blocks == {"A": "B", "B": "TABLE"}


def test_simulate_evaluation_mode_records_invalid_actions_without_effects() -> None:
    initial = State({"A": "B", "B": "TABLE", "C": "TABLE"})
    invalid = Action("PICKUP", "B")
    valid = Action("PICKUP", "C")

    result = simulate(initial, [invalid, valid], strict=False)

    assert result.invalid_actions == [invalid]
    assert result.executed_actions == [valid]
    assert result.final_state.blocks == {
        "A": "B",
        "B": "TABLE",
        "C": "HAND",
    }
    assert not result.success


def test_simulate_without_goal_reports_success_when_sequence_finishes() -> None:
    result = simulate(
        State({"A": "TABLE"}),
        [Action("PICKUP", "A"), Action("PUTDOWN", "A")],
    )

    assert result.success
    assert result.final_state.blocks == {"A": "TABLE"}


def test_simulate_validates_inputs() -> None:
    with pytest.raises(TypeError):
        simulate({"A": "TABLE"}, [])  # type: ignore[arg-type]

    with pytest.raises(TypeError):
        simulate(State({"A": "TABLE"}), ["PICKUP(A)"])  # type: ignore[list-item]
