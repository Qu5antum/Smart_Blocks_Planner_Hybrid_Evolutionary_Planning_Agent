"""Legality-aware Hybrid Genetic Algorithm planner for Blocks World."""

from __future__ import annotations

from dataclasses import dataclass
import random
import time
from collections.abc import Sequence

from environment import Action, State, apply_action, simulate
from evolution import (
    Chromosome,
    Population,
    calculate_fitness,
    goal_progress,
    mutate,
    single_point_crossover,
    tournament_select,
)

from .genetic_planner import GeneticPlanner
from .result import PlanningResult


@dataclass(frozen=True)
class HybridEvaluation:
    """Evaluation of one chromosome after legality-aware decoding."""

    fitness: float
    goal_reached: bool
    goal_progress: int
    plan: list[Action]
    executed_actions: list[Action]
    invalid_actions: list[Action]
    final_state: State

    @property
    def plan_length(self) -> int:
        return len(self.executed_actions)


def decode_chromosome(
    chromosome: Chromosome,
    initial_state: State,
    goal_state: State,
) -> HybridEvaluation:
    """Decode genes against the legal actions of the state at each step.

    A gene is a preference, not a permanent action identifier.  Consequently,
    the same gene may select different actions after a state transition.
    """
    if not isinstance(chromosome, Chromosome):
        raise TypeError("chromosome must be a Chromosome instance")
    if not isinstance(initial_state, State) or not isinstance(goal_state, State):
        raise TypeError("initial_state and goal_state must be State instances")
    if set(initial_state.blocks) != set(goal_state.blocks):
        raise ValueError("initial_state and goal_state must contain the same blocks")

    current = initial_state.copy()
    executed: list[Action] = []
    if current.is_goal(goal_state):
        fitness = calculate_fitness(
            goal_reached=True,
            goal_progress_count=goal_progress(current, goal_state),
            plan_length=0,
            invalid_actions=0,
        )
        chromosome.fitness = fitness
        chromosome.invalid_actions = 0
        return HybridEvaluation(
            fitness=fitness,
            goal_reached=True,
            goal_progress=goal_progress(current, goal_state),
            plan=[],
            executed_actions=[],
            invalid_actions=[],
            final_state=current,
        )
    for gene in chromosome.genes:
        legal_actions = current.get_legal_actions()
        if not legal_actions:
            break
        action = legal_actions[gene % len(legal_actions)]
        current = apply_action(current, action)
        executed.append(action)
        if current.is_goal(goal_state):
            break

    reached = current.is_goal(goal_state)
    progress = goal_progress(current, goal_state)
    fitness = calculate_fitness(
        goal_reached=reached,
        goal_progress_count=progress,
        plan_length=len(executed),
        invalid_actions=0,
    )
    chromosome.fitness = fitness
    chromosome.invalid_actions = 0
    return HybridEvaluation(
        fitness=fitness,
        goal_reached=reached,
        goal_progress=progress,
        plan=list(executed),
        executed_actions=list(executed),
        invalid_actions=[],
        final_state=current,
    )


# Private alias kept for callers that treated decoding as an implementation helper.
_decode_chromosome = decode_chromosome


class HybridPlanner:
    """Genetic planner that executes only actions legal in the current state."""

    def __init__(
        self,
        population_size: int = 100,
        max_generations: int = 200,
        chromosome_length: int = 20,
        mutation_rate: float = 0.10,
        crossover_rate: float = 0.80,
        elitism: int = 2,
        tournament_size: int = 3,
        seed: int | None = None,
        time_limit: float | None = None,
    ) -> None:
        self.population_size = GeneticPlanner._positive_int(population_size, "population_size")
        self.max_generations = GeneticPlanner._non_negative_int(max_generations, "max_generations")
        self.chromosome_length = GeneticPlanner._non_negative_int(chromosome_length, "chromosome_length")
        self.mutation_rate = GeneticPlanner._rate(mutation_rate, "mutation_rate")
        self.crossover_rate = GeneticPlanner._rate(crossover_rate, "crossover_rate")
        self.elitism = GeneticPlanner._non_negative_int(elitism, "elitism")
        self.tournament_size = GeneticPlanner._positive_int(tournament_size, "tournament_size")
        if self.tournament_size > self.population_size:
            raise ValueError("tournament_size cannot exceed population_size")
        if seed is not None and (isinstance(seed, bool) or not isinstance(seed, int)):
            raise TypeError("seed must be an integer or None")
        if time_limit is not None:
            if isinstance(time_limit, bool) or not isinstance(time_limit, (int, float)):
                raise TypeError("time_limit must be a number or None")
            if time_limit <= 0:
                raise ValueError("time_limit must be positive")
        self.seed = seed
        self.time_limit = time_limit

    def _parameters(self) -> dict[str, object]:
        return {
            "population_size": self.population_size,
            "max_generations": self.max_generations,
            "chromosome_length": self.chromosome_length,
            "mutation_rate": self.mutation_rate,
            "crossover_rate": self.crossover_rate,
            "elitism": self.elitism,
            "tournament_size": self.tournament_size,
            "time_limit": self.time_limit,
        }

    def _result(self, *, success: bool, plan: list[Action], started_at: float,
                explored_states: int, fitness_history: list[float]) -> PlanningResult:
        return PlanningResult(
            success=success,
            plan=list(plan),
            execution_time=time.perf_counter() - started_at,
            explored_states=explored_states,
            fitness_history=list(fitness_history),
            seed=self.seed,
            parameters=self._parameters(),
        )

    def solve(self, initial_state: State, goal_state: State) -> PlanningResult:
        if not isinstance(initial_state, State) or not isinstance(goal_state, State):
            raise TypeError("initial_state and goal_state must be State instances")
        if set(initial_state.blocks) != set(goal_state.blocks):
            raise ValueError("initial_state and goal_state must contain the same blocks")
        if not initial_state.blocks:
            raise ValueError("at least one block is required")

        started_at = time.perf_counter()
        rng = random.Random(self.seed)
        action_count = len(GeneticPlanner.build_action_library(sorted(initial_state.blocks)))
        population = Population.random(
            size=self.population_size,
            chromosome_length=self.chromosome_length,
            action_count=action_count,
            rng=rng,
        )
        explored_states = 0
        history: list[float] = []
        best: HybridEvaluation | None = None

        for _generation in range(self.max_generations):
            evaluations: dict[int, HybridEvaluation] = {}
            for chromosome in population.chromosomes:
                evaluation = decode_chromosome(chromosome, initial_state, goal_state)
                evaluations[id(chromosome)] = evaluation
                explored_states += 1

            population.sort_by_fitness()
            current = evaluations[id(population.best)]
            if best is None or current.fitness > best.fitness:
                best = current
            history.append(best.fitness)

            if current.goal_reached:
                checked = simulate(initial_state, current.executed_actions, goal_state, strict=True)
                if not checked.success or checked.invalid_actions:
                    raise RuntimeError("Hybrid planner produced an invalid successful plan")
                return self._result(success=True, plan=current.executed_actions,
                                    started_at=started_at, explored_states=explored_states,
                                    fitness_history=history)
            if self.time_limit is not None and time.perf_counter() - started_at >= self.time_limit:
                break

            next_chromosomes = population.elites(min(self.elitism, self.population_size))
            while len(next_chromosomes) < self.population_size:
                first = tournament_select(population, self.tournament_size, rng)
                second = tournament_select(population, self.tournament_size, rng)
                child_one, child_two = single_point_crossover(first, second, self.crossover_rate, rng)
                next_chromosomes.append(mutate(child_one, action_count, self.mutation_rate, rng))
                if len(next_chromosomes) < self.population_size:
                    next_chromosomes.append(mutate(child_two, action_count, self.mutation_rate, rng))
            population = Population(next_chromosomes)

        if best is None:
            return self._result(success=False, plan=[], started_at=started_at,
                                explored_states=0, fitness_history=[])
        return self._result(success=False, plan=best.executed_actions, started_at=started_at,
                            explored_states=explored_states, fitness_history=history)


HybridGeneticPlanner = HybridPlanner
