"""Benchmark scenarios, planner discovery, and experiment execution.

This module defines the standard Easy/Medium/Hard Blocks World scenarios,
discovers teammate planners from ``planners/`` when available, and executes
reproducible multi-seed benchmarks with execution time measured separately
from any dashboard rendering.
"""

from __future__ import annotations

import importlib
import inspect
import json
import random
import time
from dataclasses import asdict, dataclass, field
from typing import Any, Callable, Protocol, Sequence

from environment import Action, State, apply_action, get_legal_actions

from .metrics import (
    AggregateMetrics,
    PlanningResult,
    RunMetrics,
    aggregate_runs,
    evaluate_run,
    summary_rows,
)

ALGORITHM_BFS = "BFS"
ALGORITHM_GA = "Genetic Algorithm"
ALGORITHM_HYBRID_GA = "Hybrid Genetic Algorithm"

DEFAULT_SEEDS: tuple[int, ...] = (42, 43, 44, 45, 46)


class PlannerProtocol(Protocol):
    """Minimal planner interface defined in ``docs/CONTRACT.en.md``."""

    def solve(self, initial_state: State, goal_state: State) -> Any:
        """Return a ``PlanningResult``-compatible object."""


PlannerFactory = Callable[[int | None, dict[str, Any]], PlannerProtocol]


@dataclass(frozen=True)
class Scenario:
    """A benchmark problem with validated initial and goal states."""

    name: str
    difficulty: str
    description: str
    initial_state: State
    goal_state: State


@dataclass
class BenchmarkReport:
    """Complete output of a benchmark run across scenarios and algorithms."""

    runs: list[RunMetrics]
    aggregates: list[AggregateMetrics]
    seeds: list[int]
    parameters: dict[str, Any] = field(default_factory=dict)

    def to_rows(self) -> list[dict[str, Any]]:
        """Return flat summary rows suitable for tables and charts."""
        return summary_rows(self.aggregates)

    def to_json(self) -> str:
        """Serialize the benchmark report to formatted JSON."""
        payload = {
            "seeds": self.seeds,
            "parameters": self.parameters,
            "aggregates": [asdict(a) for a in self.aggregates],
            "runs": [asdict(r) for r in self.runs],
        }
        return json.dumps(payload, indent=2)


def get_default_scenarios() -> list[Scenario]:
    """Return the three canonical benchmark scenarios (3, 4, and 5 blocks)."""
    return [
        Scenario(
            name="Scenario 1 — Easy (3 Blocks)",
            difficulty="Easy",
            description="Stack three table blocks A, B, C into a single tower A -> B -> C.",
            initial_state=State(
                {
                    "A": State.TABLE,
                    "B": State.TABLE,
                    "C": State.TABLE,
                }
            ),
            goal_state=State(
                {
                    "A": "B",
                    "B": "C",
                    "C": State.TABLE,
                }
            ),
        ),
        Scenario(
            name="Scenario 2 — Medium (4 Blocks)",
            difficulty="Medium",
            description="Unstack two pairs (A on B, C on D) and build a 4-block tower D -> C -> B -> A.",
            initial_state=State(
                {
                    "A": "B",
                    "B": State.TABLE,
                    "C": "D",
                    "D": State.TABLE,
                }
            ),
            goal_state=State(
                {
                    "D": "C",
                    "C": "B",
                    "B": "A",
                    "A": State.TABLE,
                }
            ),
        ),
        Scenario(
            name="Scenario 3 — Hard (5 Blocks)",
            difficulty="Hard",
            description="Reorganize two stacks (A->B->C and D->E) into a single inverted 5-block tower E->D->C->B->A.",
            initial_state=State(
                {
                    "A": "B",
                    "B": "C",
                    "C": State.TABLE,
                    "D": "E",
                    "E": State.TABLE,
                }
            ),
            goal_state=State(
                {
                    "E": "D",
                    "D": "C",
                    "C": "B",
                    "B": "A",
                    "A": State.TABLE,
                }
            ),
        ),
    ]


class DemoPlanner:
    """Lightweight placeholder planner used only until teammate planners are merged.

    It uses ``environment.get_legal_actions`` and ``apply_action`` to produce a
    short legal exploratory walk (never mutating caller states) so the
    dashboard, renderer, and benchmark pipeline can be exercised end-to-end
    before ``planners/`` is added.
    """

    def __init__(
        self,
        mode: str = ALGORITHM_HYBRID_GA,
        *,
        seed: int | None = 42,
        max_steps: int = 12,
        generations: int = 20,
    ) -> None:
        self.mode = mode
        self.seed = seed
        self.max_steps = max_steps
        self.generations = generations

    def solve(self, initial_state: State, goal_state: State) -> PlanningResult:
        start_time = time.perf_counter()
        rng = random.Random(self.seed)
        current = initial_state.copy()
        plan: list[Action] = []
        explored = 1
        invalid_count = 0

        if current.is_goal(goal_state):
            return PlanningResult(
                success=True,
                plan=[],
                execution_time=time.perf_counter() - start_time,
                explored_states=1,
                fitness_history=[1000.0] if self.mode != ALGORITHM_BFS else [],
                invalid_actions=0,
                generations=1 if self.mode != ALGORITHM_BFS else 0,
                evaluated_chromosomes=1 if self.mode != ALGORITHM_BFS else 0,
                seed=self.seed,
            )

        for _ in range(self.max_steps):
            legal = get_legal_actions(current)
            if not legal:
                break
            action = rng.choice(legal)
            current = apply_action(current, action)
            plan.append(action)
            explored += 1
            if current.is_goal(goal_state):
                break

        success = current.is_goal(goal_state)
        fitness_history: list[float] = []
        generations = 0
        evaluated = 0

        if self.mode != ALGORITHM_BFS:
            generations = self.generations
            evaluated = self.generations * 20
            base = 20.0 if self.mode == ALGORITHM_HYBRID_GA else -10.0
            if self.mode == ALGORITHM_GA:
                invalid_count = rng.randint(1, 5)
            for gen in range(generations):
                progress = base + gen * (3.5 if self.mode == ALGORITHM_HYBRID_GA else 1.5)
                fitness_history.append(round(progress, 2))
            if success:
                fitness_history[-1] = 1000.0 + len(goal_state.blocks) * 20 - 2 * len(plan)

        return PlanningResult(
            success=success,
            plan=plan,
            execution_time=time.perf_counter() - start_time,
            explored_states=explored,
            fitness_history=fitness_history,
            invalid_actions=invalid_count,
            generations=generations,
            evaluated_chromosomes=evaluated,
            seed=self.seed,
        )


def _instantiate_with_supported_kwargs(
    cls: type[Any], seed: int | None, params: dict[str, Any]
) -> Any:
    """Pass only keyword arguments accepted by ``cls.__init__``."""
    sig = inspect.signature(cls.__init__)
    accepted = set(sig.parameters) - {"self"}
    has_var_kw = any(
        p.kind == inspect.Parameter.VAR_KEYWORD for p in sig.parameters.values()
    )

    candidate_kwargs = dict(params)
    if seed is not None:
        if "seed" in accepted or has_var_kw:
            candidate_kwargs["seed"] = seed
        elif "random_seed" in accepted:
            candidate_kwargs["random_seed"] = seed

    if has_var_kw:
        return cls(**candidate_kwargs)

    filtered = {k: v for k, v in candidate_kwargs.items() if k in accepted}
    return cls(**filtered)


def _try_load_planner_factory(
    module_name: str, class_candidates: Sequence[str]
) -> PlannerFactory | None:
    """Import a teammate planner class from ``planners/`` if it exists."""
    try:
        module = importlib.import_module(module_name)
    except ModuleNotFoundError:
        return None

    for cls_name in class_candidates:
        cls = getattr(module, cls_name, None)
        if inspect.isclass(cls) and hasattr(cls, "solve"):
            def _factory(
                seed: int | None,
                params: dict[str, Any],
                _cls: type[Any] = cls,
            ) -> PlannerProtocol:
                return _instantiate_with_supported_kwargs(_cls, seed, params)

            return _factory

    return None


def discover_planners() -> dict[str, PlannerFactory]:
    """Discover real planners implemented under ``planners/``.

    Returns a mapping from algorithm display name to a factory callable.
    Only planners that are actually present and importable are returned.
    """
    specs: list[tuple[str, str, tuple[str, ...]]] = [
        (ALGORITHM_BFS, "planners.bfs_planner", ("BFSPlanner", "BfsPlanner")),
        (
            ALGORITHM_GA,
            "planners.genetic_planner",
            ("GeneticPlanner", "UnconstrainedGeneticPlanner", "GAPlanner"),
        ),
        (
            ALGORITHM_HYBRID_GA,
            "planners.hybrid_planner",
            ("HybridPlanner", "HybridGeneticPlanner", "HybridGAPlanner"),
        ),
    ]

    found: dict[str, PlannerFactory] = {}
    for algo_name, module_name, class_candidates in specs:
        factory = _try_load_planner_factory(module_name, class_candidates)
        if factory is not None:
            found[algo_name] = factory
    return found


def build_demo_planners() -> dict[str, PlannerFactory]:
    """Return placeholder demo factories for all three algorithm slots."""
    return {
        ALGORITHM_BFS: lambda seed, params: DemoPlanner(
            ALGORITHM_BFS, seed=seed, max_steps=int(params.get("chromosome_length", 12))
        ),
        ALGORITHM_GA: lambda seed, params: DemoPlanner(
            ALGORITHM_GA,
            seed=seed,
            max_steps=int(params.get("chromosome_length", 12)),
            generations=int(params.get("max_generations", 20)),
        ),
        ALGORITHM_HYBRID_GA: lambda seed, params: DemoPlanner(
            ALGORITHM_HYBRID_GA,
            seed=seed,
            max_steps=int(params.get("chromosome_length", 12)),
            generations=int(params.get("max_generations", 20)),
        ),
    }


def run_benchmark(
    scenarios: Sequence[Scenario],
    planners: dict[str, PlannerFactory],
    *,
    seeds: Sequence[int] = DEFAULT_SEEDS,
    parameters: dict[str, Any] | None = None,
) -> BenchmarkReport:
    """Run all provided planners across all scenarios and aggregate metrics.

    - Deterministic algorithms (``BFS``) are run once per scenario.
    - Evolutionary algorithms are run once per seed in ``seeds``.
    - Planner execution time is measured directly around ``planner.solve(...)``.
    - Caller states are copied before each run so no planner can mutate them.
    """
    params = dict(parameters or {})
    seed_list = list(seeds)
    runs: list[RunMetrics] = []

    for scenario in scenarios:
        for algo_name, factory in planners.items():
            algo_seeds: list[int | None] = (
                [None] if algo_name == ALGORITHM_BFS else list(seed_list)
            )
            for seed in algo_seeds:
                planner = factory(seed, params)
                init_copy = scenario.initial_state.copy()
                goal_copy = scenario.goal_state.copy()

                t0 = time.perf_counter()
                result = planner.solve(init_copy, goal_copy)
                elapsed = time.perf_counter() - t0

                run_metrics = evaluate_run(
                    scenario.name,
                    algo_name,
                    scenario.initial_state,
                    scenario.goal_state,
                    result,
                    seed=seed,
                    measured_time=elapsed,
                )
                runs.append(run_metrics)

    aggregates = aggregate_runs(runs)
    return BenchmarkReport(
        runs=runs,
        aggregates=aggregates,
        seeds=seed_list,
        parameters=params,
    )
