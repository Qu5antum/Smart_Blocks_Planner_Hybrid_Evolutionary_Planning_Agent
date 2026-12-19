# Environment — Blocks World

This directory contains the symbolic Blocks World environment used by Smart Blocks Planner. It represents complete block configurations, validates state invariants, checks action preconditions, applies atomic state transitions, generates legal actions, and simulates action sequences.

## Public API

The main environment API is exported from `environment`:

```python
from environment import (
    Action,
    InvalidActionError,
    InvalidStateError,
    SimulationResult,
    State,
    apply_action,
    get_legal_actions,
    is_legal,
    simulate,
)
```

## State representation

The `State` class in `state.py` represents a complete Blocks World configuration. Its `blocks` mapping assigns exactly one support to every block:

```python
state = State({
    "A": "TABLE",
    "B": "A",
    "C": "TABLE",
})
```

In this example, block B is on top of block A. A support can be:

- another block name;
- `State.TABLE` (`"TABLE"`), representing the table;
- `State.HAND` (`"HAND"`), representing the robot's hand.

The robot can hold at most one block. A held block cannot support another block. The state validator also rejects unknown supports, self-support, multiple direct blocks on one support, and circular stacking relationships.

Useful `State` methods are:

- `copy()` — create an independent state copy;
- `key()` — return a stable, hashable representation for visited-state tracking;
- `is_goal(goal)` — compare the complete configuration with a goal state;
- `support_of(block)` — return a block's current support;
- `is_clear(block)` — check whether no block is directly on the block;
- `held_block()` — return the held block or `None`;
- `hand_empty()` — check whether the hand is empty;
- `get_legal_actions()` — return the currently legal actions in deterministic order.

Invalid configurations raise `InvalidStateError` during construction.

## Actions

The `actions.py` module defines the four basic Blocks World actions:

- `PICKUP(A)` — pick up clear block A from the table while the hand is empty;
- `PUTDOWN(A)` — put held block A down on the table;
- `STACK(A, B)` — place held block A on clear block B;
- `UNSTACK(A, B)` — remove clear block A from block B while the hand is empty.

Actions are immutable and created as follows:

```python
pickup = Action("PICKUP", "A")
putdown = Action("PUTDOWN", "A")
stack = Action("STACK", "A", "B")
unstack = Action("UNSTACK", "A", "B")
```

Their string representations are stable:

```python
str(pickup)  # "PICKUP(A)"
str(stack)   # "STACK(A, B)"
```

## Action validation and application

Use `is_legal()` to check an action without modifying the state:

```python
state = State({"A": "TABLE", "B": "TABLE"})
action = Action("PICKUP", "A")

if is_legal(state, action):
    print("The action is legal")
```

The same check is available through the action object:

```python
action.is_legal(state)
```

Apply a legal action with `apply_action()`:

```python
next_state = apply_action(state, action)
```

`apply_action()` always returns a new validated `State`; it never modifies the input state. Applying an illegal action raises `InvalidActionError` before any effects are applied. This guarantees atomic transitions and prevents partial state updates.

## Legal-action generation

Use either the module-level function or the equivalent `State` method:

```python
actions = get_legal_actions(state)
actions_from_state = state.get_legal_actions()
assert actions == actions_from_state
```

The result contains every action that satisfies its preconditions and no illegal actions. Its order is deterministic:

1. `PICKUP`
2. `PUTDOWN`
3. `STACK`
4. `UNSTACK`

Within each group, block names and target names are sorted. This makes BFS results reproducible and allows Hybrid GA genes to select actions by stable index.

For example:

```python
state = State({"A": "TABLE", "B": "TABLE"})
get_legal_actions(state)
# [Action("PICKUP", "A"), Action("PICKUP", "B")]
```

## Simulating action sequences

The `simulator.py` module provides `SimulationResult` and `simulate()` for executing a sequence of actions with the shared symbolic rules.

```python
initial = State({"A": "TABLE", "B": "TABLE"})
goal = State({"A": "B", "B": "TABLE"})
actions = [Action("PICKUP", "A"), Action("STACK", "A", "B")]

result = simulate(initial, actions, goal)

result.success           # True
result.final_state       # State({"A": "B", "B": "TABLE"})
result.executed_actions  # both actions
result.invalid_actions   # []
```

The simulator always starts from a copy of `initial_state`, so the caller's state remains unchanged. It calls the common `is_legal()` and `apply_action()` functions rather than implementing a second set of action rules.

### Strict mode

Strict mode is the default and is intended for BFS and Hybrid Planner execution:

```python
result = simulate(initial, actions, goal, strict=True)
```

The first illegal action raises `InvalidActionError`.

### Evaluation mode

Use `strict=False` for unconstrained GA chromosome evaluation:

```python
result = simulate(initial, candidate_actions, goal, strict=False)
```

In evaluation mode, illegal actions are added to `result.invalid_actions`, do not change the state, and execution continues with the next action. Legal actions are added to `result.executed_actions`.

`success` is calculated as follows:

- with a goal: the final state must exactly match the goal;
- without a goal: the sequence must contain no invalid actions.

The invalid-action list remains available separately so the fitness function can penalize illegal proposals.

## Tests

Environment tests are located in:

- `tests/test_state.py`;
- `tests/test_actions.py`;
- `tests/test_simulator.py`.

Run all tests from the project root:

```bash
python -m pytest -q
```

The tests cover state validation, block analysis, all four action types, atomic transitions, deterministic legal-action generation, goal checking, strict simulation, evaluation-mode simulation, and preservation of the initial state.
