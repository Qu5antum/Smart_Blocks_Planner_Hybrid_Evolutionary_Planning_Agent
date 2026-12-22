"""Unconstrained Genetic Algorithm planner for Blocks World."""

from __future__ import annotations

import random
import time
from collections.abc import Sequence

from environment import Action, State
from evolution import (
    ChromosomeEvaluation,
    Population,
    evaluate_chromosome,
    mutate,
    single_point_crossover,
    tournament_select,
)

from .result import PlanningResult


class GeneticPlanner:
    """Search for a Blocks World plan with an unconstrained genetic algorithm.

    Chromosomes refer to a fixed, deterministic action library.  During
    evaluation an action may be illegal for the current state; the shared
    simulator records that action and leaves the state unchanged.
    """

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
        self.population_size = self._positive_int(population_size, "population_size")
        self.max_generations = self._non_negative_int(max_generations, "max_generations")
        self.chromosome_length = self._non_negative_int(chromosome_length, "chromosome_length")
        self.mutation_rate = self._rate(mutation_rate, "mutation_rate")
        self.crossover_rate = self._rate(crossover_rate, "crossover_rate")
        self.elitism = self._non_negative_int(elitism, "elitism")
        self.tournament_size = self._positive_int(tournament_size, "tournament_size")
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

    @staticmethod
    def _positive_int(value: int, name: str) -> int:
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} must be an integer")
        if value <= 0:
            raise ValueError(f"{name} must be positive")
        return value

    @staticmethod
    def _non_negative_int(value: int, name: str) -> int:
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} must be an integer")
        if value < 0:
            raise ValueError(f"{name} must be non-negative")
        return value

    @staticmethod
    def _rate(value: float, name: str) -> float:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"{name} must be a number")
        if not 0.0 <= value <= 1.0:
            raise ValueError(f"{name} must be between 0 and 1")
        return float(value)

    @staticmethod
    def build_action_library(blocks: Sequence[str]) -> list[Action]:
        """Build the deterministic action library used by chromosomes."""
        sorted_blocks = sorted(blocks)
        actions: list[Action] = []
        for name in ("PICKUP", "PUTDOWN"):
            actions.extend(Action(name, block) for block in sorted_blocks)
        for name in ("STACK", "UNSTACK"):
            actions.extend(
                Action(name, block, target)
                for block in sorted_blocks
                for target in sorted_blocks
                if block != target
            )
        return actions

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

    def _result(
        self,
        *,
        success: bool,
        plan: list[Action],
        started_at: float,
        explored_states: int,
        fitness_history: list[float],
    ) -> PlanningResult:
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
        """Run evolution and return the best valid plan found."""
        if not isinstance(initial_state, State) or not isinstance(goal_state, State):
            raise TypeError("initial_state and goal_state must be State instances")
        if set(initial_state.blocks) != set(goal_state.blocks):
            raise ValueError("initial_state and goal_state must contain the same blocks")
        if not initial_state.blocks:
            raise ValueError("at least one block is required")

        started_at = time.perf_counter()
        rng = random.Random(self.seed)
        action_library = self.build_action_library(sorted(initial_state.blocks))
        population = Population.random(
            size=self.population_size,
            chromosome_length=self.chromosome_length,
            action_count=len(action_library),
            rng=rng,
        )
        explored_states = 0
        fitness_history: list[float] = []
        best_evaluation: ChromosomeEvaluation | None = None

        for _generation in range(self.max_generations):
            evaluations: dict[int, ChromosomeEvaluation] = {}
            for chromosome in population.chromosomes:
                evaluation = evaluate_chromosome(
                    chromosome,
                    action_library,
                    initial_state,
                    goal_state,
                )
                evaluations[id(chromosome)] = evaluation
                explored_states += 1

            population.sort_by_fitness()
            current_evaluation = evaluations[id(population.best)]
            if best_evaluation is None or current_evaluation.fitness > best_evaluation.fitness:
                best_evaluation = current_evaluation
            fitness_history.append(best_evaluation.fitness)

            if current_evaluation.goal_reached:
                return self._result(
                    success=True,
                    plan=current_evaluation.executed_actions,
                    started_at=started_at,
                    explored_states=explored_states,
                    fitness_history=fitness_history,
                )
            if self.time_limit is not None and time.perf_counter() - started_at >= self.time_limit:
                break

            next_chromosomes = population.elites(min(self.elitism, self.population_size))
            while len(next_chromosomes) < self.population_size:
                first_parent = tournament_select(population, self.tournament_size, rng)
                second_parent = tournament_select(population, self.tournament_size, rng)
                first_child, second_child = single_point_crossover(
                    first_parent,
                    second_parent,
                    self.crossover_rate,
                    rng,
                )
                next_chromosomes.append(
                    mutate(first_child, len(action_library), self.mutation_rate, rng)
                )
                if len(next_chromosomes) < self.population_size:
                    next_chromosomes.append(
                        mutate(second_child, len(action_library), self.mutation_rate, rng)
                    )
            population = Population(next_chromosomes)

        if best_evaluation is None:
            return self._result(
                success=False,
                plan=[],
                started_at=started_at,
                explored_states=explored_states,
                fitness_history=fitness_history,
            )
        return self._result(
            success=False,
            plan=best_evaluation.executed_actions,
            started_at=started_at,
            explored_states=explored_states,
            fitness_history=fitness_history,
        )
