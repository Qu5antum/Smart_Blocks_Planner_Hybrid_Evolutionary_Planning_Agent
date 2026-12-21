"""Shared result contract for all planning algorithms."""

from __future__ import annotations

from dataclasses import dataclass, field

from environment import Action


@dataclass
class PlanningResult:
    """Result returned by BFS, GA and Hybrid GA planners."""

    success: bool
    plan: list[Action]
    execution_time: float
    explored_states: int
    fitness_history: list[float]
    seed: int | None = None
    parameters: dict[str, object] = field(default_factory=dict)
