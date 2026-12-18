# AGENTS.md — Smart Blocks Planner

## Project Overview
Smart Blocks Planner is a Python project for **Evolutionary Automated Planning** using the Blocks World problem.
The system compares three planners:
- **BFS** — classical state-space search and optimal baseline for equal-cost actions.
- **GA** — unconstrained Genetic Algorithm; illegal actions are penalized and do not change the state.
- **Hybrid GA** — Genetic Algorithm whose genes select only from actions legal in the current symbolic state.

The main research question is whether symbolic action validation improves evolutionary planning compared with unconstrained evolutionary search.

## Source of Truth and Documentation
- Use **English as the single canonical language** for source code, comments, identifiers, and project documentation.
- Do not create or maintain translated duplicate documentation files.
- Read [`docs/PLAN.en.md`](docs/PLAN.en.md) for the current implementation status, active tasks, milestones, and acceptance criteria.
- Read [`docs/IMPLEMENTATION.en.md`](docs/IMPLEMENTATION.en.md) for module-level design, data contracts, action semantics, planner behavior, and interfaces.
- Keep this file as a short project guide. Put detailed plans and implementation specifications in the documentation files above.

## Core Domain Rules
- A state describes the support of each block: another block, `TABLE`, or `HAND`.
- The robot can hold at most one block at a time.
- A block is **clear** when no other block is on it.
- Only clear blocks may be picked up or unstacked.
- Implement the four actions: `PICKUP`, `PUTDOWN`, `STACK`, and `UNSTACK`.
- Every action must enforce its preconditions and apply its defined effects atomically.
- An illegal action must never partially modify a state.
- Validate states: no self-support, multiple direct blocks on one support, cycles, or more than one held block.
- Goal checking must compare the complete target configuration used by the scenario.

## Architecture
Keep responsibilities separated:
- `environment/`: state representation, action rules, simulation, and legal-action generation.
- `planners/`: BFS, unconstrained GA, and Hybrid GA.
- `evolution/`: chromosomes, populations, fitness, selection, crossover, and mutation.
- `experiments/`: benchmark scenarios, measurements, and result aggregation.
- `visualization/`: 2D rendering and dashboard components.
- `tests/`: unit and integration tests for all modules.

## Implementation Rules
- Reuse one symbolic environment and the same state/goal definitions across all planners.
- Keep action ordering deterministic, especially when decoding Hybrid GA chromosomes.
- Hybrid GA must select from the current state's legal-action list; it must not execute illegal actions.
- Unconstrained GA may propose illegal actions; count and penalize them, and leave the state unchanged when one occurs.
- Share reusable GA operators where practical, but keep the two planners' decoding/evaluation behavior distinct.
- BFS must track visited states and parent information, then reconstruct the returned plan.
- Do not claim GA is optimal or guaranteed to find a solution. Report unsuccessful runs.
- Record random seeds and experimental parameters to make GA runs reproducible.
- Measure planner execution separately from dashboard rendering.

## Development and Verification
- Agree on shared `State`, `Action`, planner input, and result interfaces before parallel implementation.
- Add or update tests whenever state rules, actions, planners, or interfaces change.
- Run `pytest` before submitting changes.
- Run the application with `streamlit run app.py` when changing dashboard or integration code.
- Keep dependencies in `requirements.txt`; avoid adding libraries unless they are needed.
- Use feature branches and focused commits; do not change shared interfaces without coordinating with the team.

## Expected Commands
```bash
pip install -r requirements.txt
pytest
streamlit run app.py
```

When a task concerns a specific module, inspect its implementation and tests first, then consult `docs/IMPLEMENTATION.en.md` for the intended behavior. Update `docs/PLAN.en.md` when active tasks or project status change.
