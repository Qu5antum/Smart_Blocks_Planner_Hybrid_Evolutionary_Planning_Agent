# Smart Blocks Planner

Smart Blocks Planner is a Python implementation of evolutionary automated planning for the Blocks World problem. It transforms a complete initial block configuration into a complete goal configuration and compares three planning approaches:

- **BFS** — a deterministic breadth-first search baseline that returns a shortest plan for equal-cost actions.
- **Unconstrained Genetic Algorithm** — evolves action sequences that may contain illegal actions. Illegal actions are counted, penalized, and leave the state unchanged.
- **Hybrid Genetic Algorithm** — evolves integer action preferences and decodes each gene against the legal actions available in the current symbolic state.

The project uses one shared symbolic environment for state validation, action semantics, simulation, and goal checking. The Streamlit dashboard connects the three production planners to interactive 2D visualization and reproducible benchmark experiments.

## Current implementation

The project contains the following completed components:

- validated Blocks World states with `TABLE` and `HAND` supports;
- atomic `PICKUP`, `PUTDOWN`, `STACK`, and `UNSTACK` actions;
- deterministic legal-action generation;
- strict and evaluation-mode plan simulation;
- BFS with visited-state tracking, parent reconstruction, search limits, and plan verification;
- unconstrained GA with seeded populations, selection, crossover, mutation, elitism, fitness history, and invalid-action penalties;
- Hybrid GA with legality-aware chromosome decoding;
- benchmark scenarios for 3, 4, and 5 blocks;
- BFS solvability preflight before benchmark measurements;
- multi-seed experiment execution and metric aggregation;
- Streamlit dashboard with custom states, preset scenarios, plan execution, charts, and JSON report download;
- Matplotlib rendering for block states, fitness history, and comparison charts;
- unit and integration tests for the environment, evolution modules, planners, experiments, and dashboard helpers.

The production dashboard requires all three real planners. It does not use a demo planner fallback.

## Requirements

- Python 3.11 or newer
- NumPy
- Matplotlib
- Streamlit
- Pytest

Pinned dependencies are listed in [`requirements.txt`](requirements.txt).

## Installation

Create and activate a virtual environment from the repository root.

### Windows PowerShell

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### macOS or Linux

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Run the dashboard

```powershell
streamlit run app.py
```

The dashboard has two tabs:

1. **Interactive Planner & 2D View**
   - choose a preset or define a custom state;
   - select BFS, Genetic Algorithm, or Hybrid Genetic Algorithm;
   - configure evolutionary parameters and random seeds;
   - run a planner;
   - inspect the initial, goal, and current states;
   - execute the returned plan one action at a time;
   - view timing, plan length, invalid actions, explored states, and fitness history.

2. **Benchmark & Comparisons**
   - select the standard 3-, 4-, and 5-block scenarios;
   - choose the number of evolutionary seeds;
   - run BFS, GA, and Hybrid GA on the same scenarios;
   - view aggregated tables and comparison charts;
   - download the complete benchmark report as JSON.

Planner execution time is measured around `planner.solve(...)`, before dashboard rendering.

## Run the tests

```powershell
python -m pytest -q
```

The test suite covers:

- state validation and copying;
- clear-block and hand queries;
- all four action types and their preconditions;
- atomic state transitions;
- strict and non-strict simulation;
- chromosome and population operations;
- fitness, selection, crossover, and mutation;
- BFS optimality and search limits;
- GA result contracts and reproducibility;
- Hybrid GA legal-action decoding;
- integration of all three planners;
- benchmark discovery, solvability verification, metrics, and aggregation;
- 2D rendering and Streamlit smoke behavior.

## Blocks World model

A state maps every block to exactly one support. A support is another block, `TABLE`, or `HAND`.

```python
from environment import State

initial = State({
    "A": State.TABLE,
    "B": State.TABLE,
    "C": State.TABLE,
})

goal = State({
    "A": "B",
    "B": "C",
    "C": State.TABLE,
})
```

The environment rejects self-support, unknown supports, cycles, multiple children on one support, multiple held blocks, and held blocks that support another block.

## Action execution example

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
assert result.invalid_actions == []
assert initial.key() == (("A", "TABLE"), ("B", "TABLE"))
```

The four supported actions are:

| Action | Preconditions | Effect |
|---|---|---|
| `PICKUP(A)` | `A` is clear, on the table, and the hand is empty | Move `A` to `HAND` |
| `PUTDOWN(A)` | The robot holds `A` | Move `A` to `TABLE` |
| `STACK(A, B)` | The robot holds `A` and `B` is clear | Move `A` onto `B` and empty the hand |
| `UNSTACK(A, B)` | `A` is clear and directly on `B`; the hand is empty | Move `A` to `HAND` |

## Planner examples

### BFS

```python
from planners import BFSPlanner

result = BFSPlanner().solve(initial, goal)

if result.success:
    print(result.plan)
    print(result.explored_states)
```

BFS expands legal successors in deterministic order and uses `State.key()` for visited-state tracking. With equal action costs, the first solution found is shortest.

### Unconstrained Genetic Algorithm

```python
from planners import GeneticPlanner

planner = GeneticPlanner(
    population_size=100,
    max_generations=200,
    chromosome_length=20,
    mutation_rate=0.10,
    crossover_rate=0.80,
    elitism=2,
    tournament_size=3,
    seed=42,
)

result = planner.solve(initial, goal)
print(result.success)
print(result.plan)
print(result.fitness_history)
```

During evaluation, illegal proposals are recorded and do not modify the simulated state. A GA run may fail to reach the goal within its configured generation or time limit.

### Hybrid Genetic Algorithm

```python
from planners import HybridPlanner

planner = HybridPlanner(
    population_size=100,
    max_generations=200,
    chromosome_length=20,
    mutation_rate=0.10,
    crossover_rate=0.80,
    elitism=2,
    tournament_size=3,
    seed=42,
)

result = planner.solve(initial, goal)
```

Hybrid genes are preferences rather than fixed action identifiers. At every step, the planner obtains the current deterministic legal-action list and selects an action with:

```python
action_index = gene % len(legal_actions)
```

The Hybrid planner therefore does not execute illegal actions. It is not guaranteed to find a solution or an optimal plan.

## Fitness function

The evolutionary planners use the shared fitness model:

```text
Fitness =
    1000 * GoalReached
    + 20 * GoalProgress
    - 2 * PlanLength
    - 5 * InvalidActions
```

For Hybrid GA, `InvalidActions` is always zero because decoding selects only legal actions.

## Experiments

The benchmark module defines three standard scenarios:

| Scenario | Blocks | Difficulty |
|---|---:|---|
| Scenario 1 | 3 | Easy |
| Scenario 2 | 4 | Medium |
| Scenario 3 | 5 | Hard |

Before collecting experimental measurements, each selected scenario is solved with the real BFS planner. An unreachable scenario raises an error instead of producing misleading comparison results.

The benchmark records:

- goal achievement rate;
- valid returned-plan rate;
- average and best successful plan length;
- execution time;
- BFS explored states;
- evolutionary evaluated chromosomes;
- generations;
- invalid actions;
- mean fitness history;
- random seeds and benchmark parameters.

BFS runs once per scenario. Evolutionary planners run once per selected seed. Failed evolutionary runs remain in success-rate and timing calculations.

## Project structure

```text
Smart_blocks_planner/
├── environment/
│   ├── __init__.py
│   ├── state.py
│   ├── actions.py
│   └── simulator.py
├── evolution/
│   ├── __init__.py
│   ├── chromosome.py
│   ├── population.py
│   ├── fitness.py
│   ├── selection.py
│   ├── crossover.py
│   └── mutation.py
├── planners/
│   ├── __init__.py
│   ├── result.py
│   ├── bfs_planner.py
│   ├── genetic_planner.py
│   └── hybrid_planner.py
├── experiments/
│   ├── __init__.py
│   ├── benchmark.py
│   └── metrics.py
├── visualization/
│   ├── __init__.py
│   ├── dashboard.py
│   └── renderer.py
├── tests/
├── docs/
│   ├── PLAN.en.md
│   ├── IMPLEMENTATION.en.md
│   └── CONTRACT.en.md
├── app.py
├── requirements.txt
└── README.md
```

## Project documentation

- [`docs/PLAN.en.md`](docs/PLAN.en.md) — roadmap, responsibilities, acceptance criteria, and project status.
- [`docs/IMPLEMENTATION.en.md`](docs/IMPLEMENTATION.en.md) — domain model, planner behavior, dashboard design, and experiment methodology.
- [`docs/CONTRACT.en.md`](docs/CONTRACT.en.md) — shared state, action, simulator, planner-result, and integration contracts.
- [`AGENTS.md`](AGENTS.md) — repository development rules.

## Research question

The project evaluates whether legality-aware symbolic decoding improves evolutionary planning compared with an unconstrained genetic search. BFS provides the shortest-plan baseline for the tested problems. The experiment results determine the practical trade-offs between shortest-path search, unconstrained evolution, and Hybrid GA.
