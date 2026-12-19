# Smart Blocks Planner — Integration Contract

**Stage:** 6 — Team handoff before integration  
**Status:** Environment and symbolic execution contract ready  
**Canonical language:** English

This document is the handoff contract for all team members integrating BFS, the two evolutionary planners, experiments, and the dashboard. The environment is the single source of truth for state validation, action legality, state transitions, and plan simulation.

## 1. Repository files

### Delivered environment files

```text
environment/
├── __init__.py       # Public API exports
├── state.py          # State, validation, state queries
├── actions.py        # Action, legality, atomic transitions
├── simulator.py      # Plan execution and SimulationResult
└── README.md         # Environment API documentation

tests/
├── test_state.py
├── test_actions.py
└── test_simulator.py
```

### Project-level files used by the team

```text
docs/
├── PLAN.en.md
├── IMPLEMENTATION.en.md
└── CONTRACT.en.md    # This handoff contract

requirements.txt      # Pinned runtime and test dependencies
README.md             # Project overview
AGENTS.md             # Repository development rules
```

### Integration files to be added by the other team members

```text
planners/
├── bfs_planner.py
├── genetic_planner.py
└── hybrid_planner.py

evolution/
├── chromosome.py
├── population.py
├── fitness.py
├── selection.py
├── crossover.py
└── mutation.py

experiments/
├── benchmark.py
└── metrics.py

visualization/
└── dashboard.py

app.py
```

The planner and dashboard modules must import the environment through its public package API whenever possible:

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

## 2. State contract

A state is a complete mapping from every block name to exactly one support. A support is another block, `TABLE`, or `HAND`.

```python
from environment import State

initial = State({
    "A": State.TABLE,
    "B": State.TABLE,
    "C": State.TABLE,
})

stacked = State({
    "A": "B",
    "B": State.TABLE,
    "C": State.TABLE,
})
```

Important properties:

- `State.TABLE == "TABLE"` and `State.HAND == "HAND"`.
- At most one block may have support `HAND`.
- A held block may not support another block.
- Self-support, unknown supports, multiple direct children on one block, and cycles are rejected.
- `State` copies the input mapping during construction.
- `state.copy()` returns an independent state.
- `state.key()` returns a stable, hashable tuple suitable for BFS visited sets.
- `state.is_goal(goal)` compares the complete configuration, not a partial set of relations.

Useful queries:

```python
state.support_of("A")       # support name
state.is_clear("A")         # bool
state.held_block()           # block name or None
state.hand_empty()           # bool
state.get_legal_actions()    # deterministic list[Action]
```

## 3. Action contract

Actions are immutable dataclass values:

```python
from environment import Action

pickup = Action("PICKUP", "A")
putdown = Action("PUTDOWN", "A")
stack = Action("STACK", "A", "B")
unstack = Action("UNSTACK", "A", "B")
```

String forms are stable and suitable for logs and UI output:

```python
str(pickup)   # "PICKUP(A)"
str(stack)    # "STACK(A, B)"
```

Action semantics:

| Action | Preconditions | Result |
|---|---|---|
| `PICKUP(A)` | `A` is clear, on `TABLE`, and the hand is empty | `A` is moved to `HAND` |
| `PUTDOWN(A)` | `A` is held | `A` is moved to `TABLE` |
| `STACK(A, B)` | `A` is held, `B` is clear, and `A != B` | `A` is moved onto `B`; the hand becomes empty |
| `UNSTACK(A, B)` | `A` is clear and directly on `B`; the hand is empty | `A` is moved to `HAND` |

Check without changing state:

```python
from environment import is_legal

if is_legal(state, pickup):
    ...

# Equivalent object API:
pickup.is_legal(state)
```

Apply atomically and receive a new state:

```python
next_state = apply_action(state, pickup)
# state is unchanged
# next_state is validated before it is returned
```

`get_legal_actions(state)` returns every legal action exactly once in deterministic order:

1. `PICKUP` actions;
2. `PUTDOWN` actions;
3. `STACK` actions;
4. `UNSTACK` actions.

Block and target names are sorted within each group. Hybrid GA must use this order when mapping a gene to an action.

## 4. Complete plan execution example

The following is the canonical two-block plan. It can be copied into a planner or dashboard smoke test:

```python
from environment import Action, State, simulate

initial = State({
    "A": State.TABLE,
    "B": State.TABLE,
})

goal = State({
    "A": "B",
    "B": State.TABLE,
})

plan = [
    Action("PICKUP", "A"),
    Action("STACK", "A", "B"),
]

result = simulate(initial, plan, goal)

assert result.success is True
assert result.final_state.is_goal(goal)
assert result.executed_actions == plan
assert result.invalid_actions == []
assert initial.key() == (("A", "TABLE"), ("B", "TABLE"))
```

The simulator always copies the initial state. It does not mutate the caller's state.

### Strict execution

Use the default `strict=True` for BFS results, Hybrid GA results, and dashboard execution. The first illegal action raises `InvalidActionError`.

```python
result = simulate(initial, plan, goal, strict=True)
```

### Evaluation execution for unconstrained GA

Use `strict=False` when a chromosome may contain illegal actions. Illegal actions are recorded, do not modify the state, and evaluation continues:

```python
candidate = [
    Action("STACK", "A", "B"),  # illegal: A is not held
    Action("PICKUP", "A"),
    Action("STACK", "A", "B"),
]

result = simulate(initial, candidate, goal, strict=False)
assert len(result.invalid_actions) == 1
assert result.success is True
```

The unconstrained GA should use `len(result.invalid_actions)` as its invalid-action penalty. The Hybrid GA should decode only from `get_legal_actions(current_state)` and therefore produce zero invalid actions.

## 5. Shared planner result contract

All planners must expose:

```python
solve(initial_state: State, goal_state: State) -> PlanningResult
```

The shared result should contain at least:

```python
@dataclass
class PlanningResult:
    success: bool
    plan: list[Action]
    execution_time: float
    explored_states: int
    fitness_history: list[float]
```

Planner requirements:

- Do not mutate either input state.
- Return `success=False` when the configured search/evolution limit is exhausted.
- A successful `plan` must be executable from `initial_state` and end at `goal_state`.
- BFS must use `state.key()` for visited-state tracking.
- Unconstrained GA may contain invalid proposals and must evaluate them with `strict=False`.
- Hybrid GA must select only from the current state's deterministic legal-action list.
- Record random seeds and evolutionary parameters for reproducibility.

## 6. Exceptions and validation behavior

| Exception | Raised when | Handling guidance |
|---|---|---|
| `InvalidStateError` | A `State` violates a Blocks World invariant | Reject user input or benchmark data; do not continue planning |
| `InvalidActionError` | `apply_action()` or strict `simulate()` receives an illegal action | Treat as a failed strict execution; use `strict=False` only for unconstrained GA evaluation |
| `ValueError` | An `Action` has an unknown name, missing target, or an invalid target shape | Fix the action construction; this is a programming/input error |
| `TypeError` | A public function receives the wrong object type | Fix the integration boundary; do not silently coerce values |
| `KeyError` | A state query requests an unknown block | Validate block identifiers before querying |

Atomicity guarantee: an invalid action is checked before effects are applied, and the original `State` is never modified by `apply_action()` or `simulate()`.

## 7. Verification commands

From the repository root on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
python -m pytest -q
```

If the virtual environment is already active, use:

```powershell
python -m pytest -q
```

For the Streamlit application after `app.py` is added:

```powershell
streamlit run app.py
```

The current environment test suite is:

```text
tests/test_state.py
tests/test_actions.py
tests/test_simulator.py
```

Any new planner or dashboard integration must add tests and must leave the existing environment tests passing.

## 8. Integration checklist

Before merging a planner or dashboard branch, verify:

- [ ] Imports use the shared `environment` API.
- [ ] Initial and goal states are complete `State` objects.
- [ ] No module mutates a caller-owned state.
- [ ] All returned actions are `Action` instances.
- [ ] Strict execution is used for final plans.
- [ ] Unconstrained GA counts invalid actions without applying their effects.
- [ ] Hybrid GA uses deterministic legal-action ordering.
- [ ] Successful results reach the complete target configuration.
- [ ] Failure results are reported instead of being discarded.
- [ ] `python -m pytest -q` passes before integration.
