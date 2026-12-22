"""Population management for the evolutionary planners."""

from __future__ import annotations

from collections.abc import Callable, Iterable
import random

from .chromosome import Chromosome


FitnessEvaluator = Callable[[Chromosome], float]


class Population:
    """A collection of chromosomes with evaluation and elitism helpers."""

    def __init__(self, chromosomes: Iterable[Chromosome] = ()) -> None:
        """Create a population from an iterable of chromosomes.

        The population owns its list container, but the chromosome objects are
        kept as supplied so evaluators can update their metadata in place.
        """
        self.chromosomes = list(chromosomes)
        if any(not isinstance(chromosome, Chromosome) for chromosome in self.chromosomes):
            raise TypeError("population members must be Chromosome instances")

    @classmethod
    def random(
        cls,
        size: int,
        chromosome_length: int,
        action_count: int,
        rng: random.Random | None = None,
    ) -> Population:
        """Create a reproducible random population."""
        if isinstance(size, bool) or not isinstance(size, int):
            raise TypeError("size must be an integer")
        if size < 0:
            raise ValueError("size must be non-negative")
        if rng is not None and not isinstance(rng, random.Random):
            raise TypeError("rng must be an instance of random.Random or None")

        generator = rng if rng is not None else random.Random()
        return cls(
            Chromosome.random(
                length=chromosome_length,
                action_count=action_count,
                rng=generator,
            )
            for _ in range(size)
        )

    def evaluate(self, evaluator: FitnessEvaluator) -> None:
        """Evaluate every chromosome and store its numeric fitness.

        The evaluator receives each chromosome and must return a real number.
        It may also populate additional metadata such as ``invalid_actions``.
        """
        if not callable(evaluator):
            raise TypeError("evaluator must be callable")

        for chromosome in self.chromosomes:
            fitness = evaluator(chromosome)
            if isinstance(fitness, bool) or not isinstance(fitness, (int, float)):
                raise TypeError("fitness evaluator must return a number")
            chromosome.fitness = float(fitness)

    def sort_by_fitness(self) -> None:
        """Sort chromosomes in descending fitness order.

        Unevaluated chromosomes are rejected instead of being silently treated
        as having a poor score, which helps catch planner integration errors.
        Python's stable sort preserves population order for ties.
        """
        if any(chromosome.fitness is None for chromosome in self.chromosomes):
            raise ValueError("all chromosomes must be evaluated before sorting")
        self.chromosomes.sort(key=lambda chromosome: chromosome.fitness, reverse=True)

    @property
    def best(self) -> Chromosome:
        """Return the highest-fitness chromosome in the population."""
        if not self.chromosomes:
            raise ValueError("cannot get the best chromosome from an empty population")
        if any(chromosome.fitness is None for chromosome in self.chromosomes):
            raise ValueError("all chromosomes must be evaluated before selecting best")
        return max(self.chromosomes, key=lambda chromosome: chromosome.fitness)  # type: ignore[arg-type]

    def elites(self, count: int) -> list[Chromosome]:
        """Return independent copies of the best ``count`` chromosomes."""
        if isinstance(count, bool) or not isinstance(count, int):
            raise TypeError("count must be an integer")
        if count < 0:
            raise ValueError("count must be non-negative")
        if any(chromosome.fitness is None for chromosome in self.chromosomes):
            raise ValueError("all chromosomes must be evaluated before selecting elites")

        ordered = sorted(
            self.chromosomes,
            key=lambda chromosome: chromosome.fitness,  # type: ignore[arg-type]
            reverse=True,
        )
        return [chromosome.copy() for chromosome in ordered[:count]]

    def __len__(self) -> int:
        """Return the population size."""
        return len(self.chromosomes)
