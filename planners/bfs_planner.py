"""Breadth-first search planner for the Blocks World environment."""

from __future__ import annotations

from collections import deque
from time import perf_counter
from typing import TypeAlias

from environment import Action, State, apply_action, get_legal_actions, simulate

from .result import PlanningResult

StateKey: TypeAlias = tuple[tuple[str, str], ...]
ParentEntry: TypeAlias = tuple[StateKey | None, Action | None]


def _validate_inputs(initial_state: State, goal_state: State) -> None:
    if not isinstance(initial_state, State) or not isinstance(goal_state, State):
        raise TypeError("initial_state and goal_state must be State instances")
    if not initial_state.blocks:
        raise ValueError("BFS does not support empty states")
    if set(initial_state.blocks) != set(goal_state.blocks):
        raise ValueError("initial_state and goal_state must contain the same blocks")


def _validate_limit(max_explored_states: int | None) -> None:
    if max_explored_states is not None and (
        isinstance(max_explored_states, bool)
        or not isinstance(max_explored_states, int)
    ):
        raise TypeError("max_explored_states must be an int or None")
    if max_explored_states is not None and max_explored_states <= 0:
        raise ValueError("max_explored_states must be positive or None")


def _reconstruct_plan(
    parent: dict[StateKey, ParentEntry], goal_key: StateKey
) -> list[Action]:
    actions: list[Action] = []
    current_key = goal_key
    while True:
        parent_key, action = parent[current_key]
        if parent_key is None:
            break
        assert action is not None
        actions.append(action)
        current_key = parent_key
    actions.reverse()
    return actions


class BFSPlanner:
    """Deterministic, optimal breadth-first planner for equal-cost actions."""

    def __init__(self, max_explored_states: int | None = None) -> None:
        _validate_limit(max_explored_states)
        self.max_explored_states = max_explored_states

    def solve(self, initial_state: State, goal_state: State) -> PlanningResult:
        """Search for a shortest valid plan without mutating either input state."""
        _validate_inputs(initial_state, goal_state)
        start_time = perf_counter()
        parameters = {"max_explored_states": self.max_explored_states}

        if initial_state.is_goal(goal_state):
            plan: list[Action] = []
            execution_time = perf_counter() - start_time
            return PlanningResult(
                success=True,
                plan=plan,
                execution_time=execution_time,
                explored_states=0,
                fitness_history=[],
                seed=None,
                parameters=parameters,
            )

        initial = initial_state.copy()
        initial_key = initial.key()
        frontier: deque[State] = deque([initial])
        visited: set[StateKey] = {initial_key}
        parent: dict[StateKey, ParentEntry] = {initial_key: (None, None)}
        states: dict[StateKey, State] = {initial_key: initial}
        explored_states = 0
        goal_key: StateKey | None = None

        while frontier:
            current = frontier.popleft()
            current_key = current.key()
            if (
                self.max_explored_states is not None
                and explored_states >= self.max_explored_states
            ):
                break
            explored_states += 1

            for action in get_legal_actions(current):
                successor = apply_action(current, action)
                successor_key = successor.key()
                if successor_key in visited:
                    continue
                visited.add(successor_key)
                parent[successor_key] = (current_key, action)
                states[successor_key] = successor
                if successor.is_goal(goal_state):
                    goal_key = successor_key
                    frontier.clear()
                    break
                frontier.append(successor)
            if goal_key is not None:
                break

        if goal_key is None:
            return PlanningResult(
                success=False,
                plan=[],
                execution_time=perf_counter() - start_time,
                explored_states=explored_states,
                fitness_history=[],
                seed=None,
                parameters=parameters,
            )

        plan = _reconstruct_plan(parent, goal_key)
        verification = simulate(initial_state, plan, goal_state, strict=True)
        if not verification.success or not verification.final_state.is_goal(goal_state):
            raise RuntimeError("BFS reconstructed an invalid plan")
        return PlanningResult(
            success=True,
            plan=plan,
            execution_time=perf_counter() - start_time,
            explored_states=explored_states,
            fitness_history=[],
            seed=None,
            parameters=parameters,
        )


def solve(
    initial_state: State,
    goal_state: State,
    max_explored_states: int | None = None,
) -> PlanningResult:
    """Convenience function for running BFS with an optional state limit."""
    return BFSPlanner(max_explored_states=max_explored_states).solve(
        initial_state, goal_state
    )
