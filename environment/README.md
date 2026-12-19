# Environment — Blocks World

This directory contains the symbolic Blocks World environment used by Smart Blocks Planner. The environment represents block configurations, validates states, and checks and applies action preconditions and effects.

## State

The `State` class in `state.py` represents a complete Blocks World configuration.

In a state mapping, each block is mapped to the support it is currently resting on:

```python
{
    "A": "TABLE",
    "B": "A",
    "C": "TABLE",
}
```

In this example, block B is on top of block A. A support can be:

- Another block name
- `TABLE` — the table
- `HAND` — the robot's hand

The `State` class provides the following operations:

- Create and automatically validate a state.
- Create an independent copy with `copy()`.
- Generate a stable, hashable state key with `key()`.
- Compare a state with a goal using `is_goal(goal)`.
- Get a block's support with `support_of(block)`.
- Check whether a block is clear with `is_clear(block)`.
- Find the block currently held by the robot with `held_block()`.
- Check whether the robot's hand is empty with `hand_empty()`.

Invalid configurations raise `InvalidStateError`. The environment rejects circular relationships, self-supporting blocks, multiple direct blocks on the same support, and states with more than one held block.

## Action

The `actions.py` module defines the four basic Blocks World actions:

- `PICKUP(A)` — Pick up block A when it is on the table and clear.
- `PUTDOWN(A)` — Put held block A down on the table.
- `STACK(A, B)` — Place held block A on top of clear block B.
- `UNSTACK(A, B)` — Remove clear block A from block B and hold it.

Actions are created as follows:

```python
from environment import Action

pickup = Action("PICKUP", "A")
stack = Action("STACK", "A", "B")
```

## Action Validation and Application

Use `is_legal()` to check whether an action satisfies the current state's preconditions:

```python
from environment import is_legal

if is_legal(state, pickup):
    print("The action is legal")
```

The same check is available through the `Action` object:

```python
pickup.is_legal(state)
```

Apply a legal action with `apply_action()`:

```python
from environment import apply_action

next_state = apply_action(state, pickup)
```

`apply_action()` returns a new `State` and does not modify the original state. Attempting to apply an illegal action raises `InvalidActionError`. This guarantees that illegal actions cannot leave partial changes in the state.

## Generating Legal Actions

Use `get_legal_actions()` to obtain every action that can currently be executed:

```python
from environment import get_legal_actions

actions = get_legal_actions(state)
```

Actions are returned in a deterministic order. This is important for reproducible BFS, Hybrid GA, and experiment results.

## Tests

Environment tests are located in `tests/test_state.py` and `tests/test_actions.py`.

Run the tests from the project root with:

```bash
python -m pytest -q
```

The tests cover state validation, block analysis, legal and illegal cases for all four actions, atomic action application, and deterministic legal-action generation.
