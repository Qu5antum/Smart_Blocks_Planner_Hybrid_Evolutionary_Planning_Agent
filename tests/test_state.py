import pytest

from environment.state import InvalidStateError, State


def test_state_on_table_has_stable_key_and_basic_properties() -> None:
    state = State({"C": "TABLE", "A": "TABLE", "B": "TABLE"})

    assert state.key() == (("A", "TABLE"), ("B", "TABLE"), ("C", "TABLE"))
    assert state.hand_empty()
    assert state.held_block() is None
    assert state.support_of("A") == "TABLE"
    assert state.is_clear("A")


def test_stacked_state_detects_clear_and_occupied_blocks() -> None:
    state = State({"A": "B", "B": "TABLE", "C": "TABLE"})

    assert state.is_clear("A")
    assert not state.is_clear("B")
    assert state.support_of("A") == "B"


def test_held_block_and_hand_empty() -> None:
    state = State({"A": "HAND", "B": "TABLE"})

    assert state.held_block() == "A"
    assert not state.hand_empty()
    assert state.is_clear("A")


def test_copy_is_independent() -> None:
    original = State({"A": "TABLE", "B": "TABLE"})
    copied = original.copy()
    copied.blocks["A"] = "HAND"

    assert original.support_of("A") == "TABLE"
    assert copied.support_of("A") == "HAND"


def test_state_key_is_independent_of_dictionary_order() -> None:
    first = State({"A": "TABLE", "B": "A", "C": "TABLE"})
    second = State({"C": "TABLE", "B": "A", "A": "TABLE"})

    assert first.key() == second.key()
    assert first.is_goal(second)


@pytest.mark.parametrize(
    "blocks, message",
    [
        ({"A": "A"}, "support itself"),
        ({"A": "B", "B": "A"}, "Circular"),
        ({"A": "B", "C": "B", "B": "TABLE"}, "multiple"),
        ({"A": "HAND", "B": "HAND"}, "more than one"),
        ({"A": "HAND", "B": "A"}, "Held block"),
        ({"A": "MISSING"}, "unknown support"),
    ],
)
def test_invalid_states_are_rejected(blocks: dict[str, str], message: str) -> None:
    with pytest.raises(InvalidStateError, match=message):
        State(blocks)


def test_unknown_block_queries_are_rejected() -> None:
    state = State({"A": "TABLE"})

    with pytest.raises(KeyError):
        state.is_clear("B")
    with pytest.raises(KeyError):
        state.support_of("B")


def test_is_goal_requires_a_state_instance() -> None:
    state = State({"A": "TABLE"})

    with pytest.raises(TypeError):
        state.is_goal({"A": "TABLE"})  # type: ignore[arg-type]
