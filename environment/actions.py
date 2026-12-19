"""Action model for the Blocks World environment."""

from __future__ import annotations

from dataclasses import dataclass

from .state import State


class InvalidActionError(ValueError):
    """Raised when an action cannot be executed in the given state."""


_ACTION_ORDER = {"PICKUP": 0, "PUTDOWN": 1, "STACK": 2, "UNSTACK": 3}
_ACTION_NAMES = frozenset(_ACTION_ORDER)


@dataclass(frozen=True)
class Action:
    """A symbolic Blocks World action.

    ``block`` is the block being moved. ``target`` is required for STACK and
    UNSTACK and is omitted for PICKUP and PUTDOWN.
    """

    name: str
    block: str
    target: str | None = None

    def __post_init__(self) -> None:
        if self.name not in _ACTION_NAMES:
            raise ValueError(f"Unknown action name: {self.name!r}")
        
        if not isinstance(self.block, str) or not self.block:
            raise ValueError("Action block must be a non-empty string")
        
        if self.name in {"STACK", "UNSTACK"}:
            if not isinstance(self.target, str) or not self.target:
                raise ValueError(f"{self.name} requires a target block")
            
        elif self.target is not None:
            raise ValueError(f"{self.name} does not accept a target")

    def is_legal(self, state: State) -> bool:
        """Return whether this action satisfies its preconditions."""
        return is_legal(state, self)

    def apply(self, state: State) -> State:
        """Apply this action and return a new state."""
        return apply_action(state, self)

    def __str__(self) -> str:
        if self.target is None:
            return f"{self.name}({self.block})"
        return f"{self.name}({self.block}, {self.target})"


def is_legal(state: State, action: Action) -> bool:
    """Check action preconditions without changing ``state``."""
    if not isinstance(state, State):
        raise TypeError("state must be a State instance")
    
    if not isinstance(action, Action):
        raise TypeError("action must be an Action instance")
    
    if action.block not in state.blocks:
        return False

    block = action.block

    if action.name == "PICKUP":
        return (
            state.support_of(block) == State.TABLE
            and state.is_clear(block)
            and state.hand_empty()
        )

    if action.name == "PUTDOWN":
        return state.support_of(block) == State.HAND

    if action.name == "STACK":
        assert action.target is not None

        return (
            block != action.target
            and state.support_of(block) == State.HAND
            and action.target in state.blocks
            and state.is_clear(action.target)
        )

    # UNSTACK
    assert action.target is not None

    return (
        state.support_of(block) == action.target
        and state.is_clear(block)
        and state.hand_empty()
    )


def apply_action(state: State, action: Action) -> State:
    """Apply a legal action atomically and return the resulting new state.

    The input state is never modified. Invalid actions raise
    :class:`InvalidActionError` before any effects are applied.
    """
    if not is_legal(state, action):
        raise InvalidActionError(f"Illegal action {action} for state {state.key()}")

    next_blocks = state.blocks.copy()
    block = action.block

    if action.name == "PICKUP" or action.name == "UNSTACK":
        next_blocks[block] = State.HAND

    elif action.name == "PUTDOWN":
        next_blocks[block] = State.TABLE

    else:  # STACK
        assert action.target is not None
        next_blocks[block] = action.target

    return State(next_blocks)


def get_legal_actions(state: State) -> list[Action]:
    """Return all currently legal actions in deterministic order."""
    if not isinstance(state, State):
        raise TypeError("state must be a State instance")

    actions: list[Action] = []
    blocks = sorted(state.blocks)

    for name in ("PICKUP", "PUTDOWN", "STACK", "UNSTACK"):
        if name in {"PICKUP", "PUTDOWN"}:
            candidates = (Action(name, block) for block in blocks)

        else:
            candidates = (
                Action(name, block, target)
                for block in blocks
                for target in blocks
                if block != target
            )

        actions.extend(action for action in candidates if is_legal(state, action))

    return actions
