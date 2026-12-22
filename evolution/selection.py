"""Selection operators for the evolutionary planners."""

from __future__ import annotations

import random

from .chromosome import Chromosome
from .population import Population


def tournament_select(
    population: Population,
    tournament_size: int = 3,
    rng: random.Random | None = None,
) -> Chromosome:
    """Select and copy the fittest chromosome from a random tournament.

    Tournament members are sampled without replacement.  The population must
    already be evaluated because selection is based on stored fitness values.
    """
    if not isinstance(population, Population):
        raise TypeError("population must be a Population instance")
    if isinstance(tournament_size, bool) or not isinstance(tournament_size, int):
        raise TypeError("tournament_size must be an integer")
    if tournament_size <= 0:
        raise ValueError("tournament_size must be positive")
    if not population.chromosomes:
        raise ValueError("cannot select from an empty population")
    if tournament_size > len(population):
        raise ValueError("tournament_size cannot exceed population size")
    if rng is not None and not isinstance(rng, random.Random):
        raise TypeError("rng must be an instance of random.Random or None")
    if any(chromosome.fitness is None for chromosome in population.chromosomes):
        raise ValueError("all chromosomes must be evaluated before selection")

    generator = rng if rng is not None else random.Random()
    candidates = generator.sample(population.chromosomes, tournament_size)
    winner = max(candidates, key=lambda chromosome: chromosome.fitness)  # type: ignore[arg-type]
    return winner.copy()
