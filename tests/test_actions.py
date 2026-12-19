import pytest

from environment.actions import (
    Action,
    InvalidActionError,
    apply_action,
    get_legal_actions,
    is_legal,
)
from environment.state import State


def test_pickup_legal_from_table() -> None:
    state = State({"A": "TABLE", "B": "TABLE"})

    result = apply_action(state, Action("PICKUP", "A"))

    assert result.blocks == {"A": "HAND", "B": "TABLE"}
    assert state.blocks == {"A": "TABLE", "B": "TABLE"}


def test_pickup_illegal_when_block_is_not_clear() -> None:
    state = State({"A": "B", "B": "TABLE"})
    action = Action("PICKUP", "B")

    assert not is_legal(state, action)
    with pytest.raises(InvalidActionError):
        apply_action(state, action)
    assert state.blocks == {"A": "B", "B": "TABLE"}


def test_pickup_illegal_when_hand_is_occupied() -> None:
    state = State({"A": "HAND", "B": "TABLE"})

    assert not Action("PICKUP", "B").is_legal(state)


def test_putdown_legal_while_holding_block() -> None:
    state = State({"A": "HAND", "B": "TABLE"})

    result = apply_action(state, Action("PUTDOWN", "A"))

    assert result.blocks == {"A": "TABLE", "B": "TABLE"}


def test_putdown_illegal_when_block_is_not_held() -> None:
    state = State({"A": "TABLE"})
    action = Action("PUTDOWN", "A")

    assert not is_legal(state, action)
    with pytest.raises(InvalidActionError):
        apply_action(state, action)


def test_stack_legal_onto_clear_block() -> None:
    state = State({"A": "HAND", "B": "TABLE"})

    result = apply_action(state, Action("STACK", "A", "B"))

    assert result.blocks == {"A": "B", "B": "TABLE"}
    assert result.hand_empty()
    assert result.is_clear("A")
    assert not result.is_clear("B")


def test_stack_illegal_onto_occupied_block() -> None:
    state = State({"A": "HAND", "B": "TABLE", "C": "B"})
    action = Action("STACK", "A", "B")

    assert not is_legal(state, action)
    with pytest.raises(InvalidActionError):
        apply_action(state, action)
    assert state.blocks == {"A": "HAND", "B": "TABLE", "C": "B"}


def test_stack_illegal_with_same_source_and_target() -> None:
    state = State({"A": "HAND"})

    assert not Action("STACK", "A", "A").is_legal(state)


def test_unstack_legal_from_clear_block() -> None:
    state = State({"A": "B", "B": "TABLE"})

    result = apply_action(state, Action("UNSTACK", "A", "B"))

    assert result.blocks == {"A": "HAND", "B": "TABLE"}
    assert result.held_block() == "A"
    assert result.is_clear("B")


def test_unstack_illegal_when_top_block_is_not_clear() -> None:
    state = State({"A": "B", "B": "C", "C": "TABLE"})
    action = Action("UNSTACK", "B", "C")

    assert not is_legal(state, action)
    with pytest.raises(InvalidActionError):
        apply_action(state, action)
    assert state.blocks == {"A": "B", "B": "C", "C": "TABLE"}


def test_unstack_illegal_when_hand_is_occupied() -> None:
    state = State({"A": "B", "B": "TABLE", "C": "HAND"})

    assert not Action("UNSTACK", "A", "B").is_legal(state)


def test_legal_actions_are_deterministic_and_complete() -> None:
    state = State({"A": "TABLE", "B": "TABLE"})

    first = get_legal_actions(state)
    second = get_legal_actions(state)

    assert first == second
    assert first == [Action("PICKUP", "A"), Action("PICKUP", "B")]


def test_unknown_block_action_is_illegal_without_modifying_state() -> None:
    state = State({"A": "TABLE"})
    action = Action("PICKUP", "B")

    assert not is_legal(state, action)
    with pytest.raises(InvalidActionError):
        apply_action(state, action)
    assert state.blocks == {"A": "TABLE"}
