"""Fitness calculation and chromosome evaluation for the unconstrained GA."""

from __future__ import annotations

from dataclasses import dataclass
from collections.abc import Sequence

from environment import Action, SimulationResult, State, simulate

from .chromosome import Chromosome


@dataclass(frozen=True)
class ChromosomeEvaluation:
    """Complete result of evaluating one chromosome."""

    fitness: float
    goal_reached: bool
    goal_progress: int
    plan: list[Action]
    executed_actions: list[Action]
    invalid_actions: list[Action]
    final_state: State

    @property
    def plan_length(self) -> int:
        """Return the number of legal actions actually executed."""
        return len(self.executed_actions)


# These constants are kept in one place so both planners can share the formula.
GOAL_REACHED_BONUS = 1000
GOAL_PROGRESS_REWARD = 20
PLAN_LENGTH_PENALTY = 2
INVALID_ACTION_PENALTY = 5


def goal_progress(state: State, goal_state: State) -> int:
    """Count block-support relationships matching the complete goal state."""
    if set(state.blocks) != set(goal_state.blocks):
        raise ValueError("state and goal_state must contain the same blocks")
    return sum(
        state.blocks[block] == goal_state.blocks[block]
        for block in goal_state.blocks
    )


def calculate_fitness(
    *,
    goal_reached: bool,
    goal_progress_count: int,
    plan_length: int,
    invalid_actions: int,
) -> float:
    """Calculate fitness using the project's canonical formula."""
    if isinstance(goal_progress_count, bool) or not isinstance(goal_progress_count, int):
        raise TypeError("goal_progress_count must be an integer")
    if isinstance(plan_length, bool) or not isinstance(plan_length, int):
        raise TypeError("plan_length must be an integer")
    if isinstance(invalid_actions, bool) or not isinstance(invalid_actions, int):
        raise TypeError("invalid_actions must be an integer")
    if goal_progress_count < 0 or plan_length < 0 or invalid_actions < 0:
        raise ValueError("fitness counts must be non-negative")

    return float(
        GOAL_REACHED_BONUS * int(goal_reached)
        + GOAL_PROGRESS_REWARD * goal_progress_count
        - PLAN_LENGTH_PENALTY * plan_length
        - INVALID_ACTION_PENALTY * invalid_actions
    )


def _actions_from_genes(
    chromosome: Chromosome,
    action_library: Sequence[Action],
) -> list[Action]:
    """Decode gene IDs into actions, rejecting IDs outside the library."""
    if not action_library and chromosome.genes:
        raise ValueError("action_library cannot be empty for a non-empty chromosome")

    actions: list[Action] = []
    for gene in chromosome.genes:
        if gene >= len(action_library):
            raise ValueError(
                f"gene {gene} is outside action library of size {len(action_library)}"
            )
        actions.append(action_library[gene])
    return actions


def evaluate_chromosome(
    chromosome: Chromosome,
    action_library: Sequence[Action],
    initial_state: State,
    goal_state: State,
) -> ChromosomeEvaluation:
    """Evaluate a chromosome using unconstrained, non-strict simulation.

    Illegal actions are retained in the proposed ``plan`` and counted in
    ``invalid_actions``.  They do not alter the simulated state because the
    environment's evaluation mode is used.
    """
    if not isinstance(chromosome, Chromosome):
        raise TypeError("chromosome must be a Chromosome instance")
    if not isinstance(initial_state, State):
        raise TypeError("initial_state must be a State instance")
    if not isinstance(goal_state, State):
        raise TypeError("goal_state must be a State instance")
    if not isinstance(action_library, Sequence):
        raise TypeError("action_library must be a sequence of Action instances")
    if any(not isinstance(action, Action) for action in action_library):
        raise TypeError("action_library must contain only Action instances")

    plan = _actions_from_genes(chromosome, action_library)
    result: SimulationResult = simulate(
        initial_state,
        plan,
        goal_state,
        strict=False,
    )
    reached = result.final_state.is_goal(goal_state)
    progress = goal_progress(result.final_state, goal_state)
    invalid_count = len(result.invalid_actions)
    fitness = calculate_fitness(
        goal_reached=reached,
        goal_progress_count=progress,
        plan_length=len(result.executed_actions),
        invalid_actions=invalid_count,
    )

    chromosome.fitness = fitness
    chromosome.invalid_actions = invalid_count

    return ChromosomeEvaluation(
        fitness=fitness,
        goal_reached=reached,
        goal_progress=progress,
        plan=plan,
        executed_actions=list(result.executed_actions),
        invalid_actions=list(result.invalid_actions),
        final_state=result.final_state,
    )
