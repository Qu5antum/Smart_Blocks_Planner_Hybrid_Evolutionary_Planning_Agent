"""Execution helpers for Blocks World action sequences."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

from .actions import Action, InvalidActionError, apply_action, is_legal
from .state import State


@dataclass
class SimulationResult:
    """Summary of executing an action sequence from an initial state."""

    final_state: State
    executed_actions: list[Action]
    invalid_actions: list[Action]
    success: bool


def simulate(
    initial_state: State,
    actions: Sequence[Action],
    goal_state: State | None = None,
    *,
    strict: bool = True,
) -> SimulationResult:
    """Execute ``actions`` from a copy of ``initial_state``.

    In strict mode, the first illegal action raises ``InvalidActionError``.
    In evaluation mode (``strict=False``), illegal actions are recorded and
    leave the current state unchanged. In both modes, legal transitions are
    checked by :func:`is_legal` and applied by :func:`apply_action`; the
    simulator does not duplicate action preconditions or effects.
    """
    if not isinstance(initial_state, State):
        raise TypeError("initial_state must be a State instance")
    if goal_state is not None and not isinstance(goal_state, State):
        raise TypeError("goal_state must be a State instance or None")

    current_state = initial_state.copy()
    executed_actions: list[Action] = []
    invalid_actions: list[Action] = []

    for action in actions:
        if not isinstance(action, Action):
            raise TypeError("actions must contain only Action instances")

        if not is_legal(current_state, action):
            if strict:
                raise InvalidActionError(
                    f"Illegal action {action} for state {current_state.key()}"
                )
            invalid_actions.append(action)
            continue

        current_state = apply_action(current_state, action)
        executed_actions.append(action)

    # Without a goal, success means that the complete sequence was executable.
    # With a goal, success means that the final state matches the target;
    # invalid actions remain available separately for fitness penalties.
    success = (
        not invalid_actions
        if goal_state is None
        else current_state.is_goal(goal_state)
    )
    return SimulationResult(
        final_state=current_state,
        executed_actions=executed_actions,
        invalid_actions=invalid_actions,
        success=success,
    )
