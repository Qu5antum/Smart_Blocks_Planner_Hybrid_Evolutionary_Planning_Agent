"""Metrics computation and aggregation for planner evaluation.

This module verifies every planner result against the shared symbolic
environment (``environment.simulate``) so that success rates, valid-plan
rates, and plan lengths are always grounded in the domain rules.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from typing import Any, Sequence

import numpy as np

from environment import Action, State, simulate


@dataclass
class PlanningResult:
    """Shared planner result contract matching ``docs/CONTRACT.en.md``.

    Teammate planners may return their own ``PlanningResult`` dataclass with
    at least the five core fields (``success``, ``plan``, ``execution_time``,
    ``explored_states``, ``fitness_history``). ``evaluate_run`` reads
    attributes dynamically so any compatible result object works seamlessly.
    """

    success: bool
    plan: list[Action]
    execution_time: float
    explored_states: int
    fitness_history: list[float] = field(default_factory=list)
    invalid_actions: int = 0
    generations: int = 0
    evaluated_chromosomes: int = 0
    seed: int | None = None


@dataclass
class RunMetrics:
    """Verified metrics recorded for a single planner run."""

    scenario_name: str
    algorithm: str
    seed: int | None
    success: bool
    valid_plan: bool
    plan_length: int
    execution_time: float
    explored_states: int
    evaluated_chromosomes: int
    generations: int
    invalid_actions: int
    fitness_history: list[float] = field(default_factory=list)


@dataclass
class AggregateMetrics:
    """Aggregated statistics across one or more runs of a (scenario, algorithm)."""

    scenario_name: str
    algorithm: str
    total_runs: int
    successful_runs: int
    goal_achievement_rate: float
    valid_plan_rate: float
    avg_execution_time: float
    avg_plan_length: float | None
    best_plan_length: int | None
    avg_explored_states: float
    avg_evaluated_chromosomes: float
    avg_generations: float
    avg_invalid_actions: float
    mean_fitness_history: list[float] = field(default_factory=list)


def evaluate_run(
    scenario_name: str,
    algorithm: str,
    initial_state: State,
    goal_state: State,
    result: Any,
    *,
    seed: int | None = None,
    measured_time: float | None = None,
) -> RunMetrics:
    """Validate a single planner result against the environment and extract metrics.

    ``simulate(..., strict=False)`` is used to independently verify how many
    actions in ``result.plan`` are legal and whether the final state actually
    matches ``goal_state``. Caller states are never mutated.
    """
    plan = list(getattr(result, "plan", []) or [])
    sim = simulate(initial_state, plan, goal_state, strict=False)

    reported_invalid = int(getattr(result, "invalid_actions", 0) or 0)
    sim_invalid = len(sim.invalid_actions)
    invalid_actions = max(reported_invalid, sim_invalid)

    # A plan is valid if no illegal action occurred during simulation or planning.
    valid_plan = invalid_actions == 0

    # A run succeeds only when the planner reports success AND the environment
    # confirms the executed plan reaches the exact goal configuration.
    reported_success = bool(getattr(result, "success", False))
    verified_success = reported_success and sim.success and (sim_invalid == 0)

    execution_time = (
        float(measured_time)
        if measured_time is not None
        else float(getattr(result, "execution_time", 0.0) or 0.0)
    )
    explored_states = int(getattr(result, "explored_states", 0) or 0)
    fitness_history = [float(v) for v in (getattr(result, "fitness_history", []) or [])]

    generations = int(getattr(result, "generations", 0) or 0)
    if generations == 0 and fitness_history:
        generations = len(fitness_history)

    evaluated_chromosomes = int(getattr(result, "evaluated_chromosomes", 0) or 0)
    if evaluated_chromosomes == 0 and fitness_history and explored_states > 0:
        # Fallback if an evolutionary planner reports search effort via explored_states.
        evaluated_chromosomes = explored_states

    run_seed = seed if seed is not None else getattr(result, "seed", None)

    return RunMetrics(
        scenario_name=scenario_name,
        algorithm=algorithm,
        seed=run_seed,
        success=verified_success,
        valid_plan=valid_plan,
        plan_length=len(sim.executed_actions),
        execution_time=execution_time,
        explored_states=explored_states,
        evaluated_chromosomes=evaluated_chromosomes,
        generations=generations,
        invalid_actions=invalid_actions,
        fitness_history=fitness_history,
    )


def _mean_fitness_curve(histories: Sequence[list[float]]) -> list[float]:
    """Compute element-wise mean fitness across runs of possibly varying lengths."""
    non_empty = [h for h in histories if h]
    if not non_empty:
        return []

    max_len = max(len(h) for h in non_empty)
    curve: list[float] = []
    for idx in range(max_len):
        # Forward-fill shorter runs that converged early with their final best fitness.
        values = [h[idx] if idx < len(h) else h[-1] for h in non_empty]
        curve.append(float(np.mean(values)))
    return curve


def aggregate_runs(runs: Sequence[RunMetrics]) -> list[AggregateMetrics]:
    """Aggregate run metrics by ``(scenario_name, algorithm)`` preserving order.

    Unsuccessful runs are always kept in rate and time calculations as
    required by the experimental protocol.
    """
    grouped: dict[tuple[str, str], list[RunMetrics]] = defaultdict(list)
    order: list[tuple[str, str]] = []

    for run in runs:
        key = (run.scenario_name, run.algorithm)
        if key not in grouped:
            order.append(key)
        grouped[key].append(run)

    aggregates: list[AggregateMetrics] = []
    for key in order:
        scenario_name, algorithm = key
        group = grouped[key]
        total = len(group)
        successful = [r for r in group if r.success]
        valid = [r for r in group if r.valid_plan]

        success_lengths = [r.plan_length for r in successful]
        avg_plan_length = (
            float(np.mean(success_lengths)) if success_lengths else None
        )
        best_plan_length = min(success_lengths) if success_lengths else None

        aggregates.append(
            AggregateMetrics(
                scenario_name=scenario_name,
                algorithm=algorithm,
                total_runs=total,
                successful_runs=len(successful),
                goal_achievement_rate=len(successful) / total,
                valid_plan_rate=len(valid) / total,
                avg_execution_time=float(np.mean([r.execution_time for r in group])),
                avg_plan_length=avg_plan_length,
                best_plan_length=best_plan_length,
                avg_explored_states=float(np.mean([r.explored_states for r in group])),
                avg_evaluated_chromosomes=float(
                    np.mean([r.evaluated_chromosomes for r in group])
                ),
                avg_generations=float(np.mean([r.generations for r in group])),
                avg_invalid_actions=float(np.mean([r.invalid_actions for r in group])),
                mean_fitness_history=_mean_fitness_curve(
                    [r.fitness_history for r in group]
                ),
            )
        )

    return aggregates


def summary_rows(aggregates: Sequence[AggregateMetrics]) -> list[dict[str, Any]]:
    """Convert aggregated metrics into flat dictionaries for tables and export."""
    rows: list[dict[str, Any]] = []
    for agg in aggregates:
        rows.append(
            {
                "Scenario": agg.scenario_name,
                "Algorithm": agg.algorithm,
                "Runs": agg.total_runs,
                "Goal Rate (%)": round(agg.goal_achievement_rate * 100.0, 1),
                "Valid Plan Rate (%)": round(agg.valid_plan_rate * 100.0, 1),
                "Avg Plan Length": (
                    round(agg.avg_plan_length, 2)
                    if agg.avg_plan_length is not None
                    else None
                ),
                "Best Plan Length": agg.best_plan_length,
                "Avg Time (ms)": round(agg.avg_execution_time * 1000.0, 3),
                "Avg Explored States": round(agg.avg_explored_states, 1),
                "Avg Evaluated Chromosomes": round(agg.avg_evaluated_chromosomes, 1),
                "Avg Generations": round(agg.avg_generations, 1),
                "Avg Invalid Actions": round(agg.avg_invalid_actions, 2),
            }
        )
    return rows
