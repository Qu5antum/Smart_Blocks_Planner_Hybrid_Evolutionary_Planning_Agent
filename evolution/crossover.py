"""Crossover operators for the evolutionary planners."""

from __future__ import annotations

import random

from .chromosome import Chromosome


def single_point_crossover(
    first_parent: Chromosome,
    second_parent: Chromosome,
    crossover_rate: float = 0.80,
    rng: random.Random | None = None,
) -> tuple[Chromosome, Chromosome]:
    """Create two children using single-point crossover.

    Parents are never modified.  When crossover does not trigger, or when the
    chromosomes are shorter than two genes, independent parent copies are
    returned.
    """
    if not isinstance(first_parent, Chromosome) or not isinstance(second_parent, Chromosome):
        raise TypeError("parents must be Chromosome instances")
    if len(first_parent) != len(second_parent):
        raise ValueError("parents must have the same chromosome length")
    if isinstance(crossover_rate, bool) or not isinstance(crossover_rate, (int, float)):
        raise TypeError("crossover_rate must be a number")
    if not 0.0 <= crossover_rate <= 1.0:
        raise ValueError("crossover_rate must be between 0 and 1")
    if rng is not None and not isinstance(rng, random.Random):
        raise TypeError("rng must be an instance of random.Random or None")

    generator = rng if rng is not None else random.Random()
    if len(first_parent) < 2 or generator.random() >= crossover_rate:
        return first_parent.copy(), second_parent.copy()

    cut = generator.randint(1, len(first_parent) - 1)
    first_genes = first_parent.genes
    second_genes = second_parent.genes

    child_one = Chromosome(first_genes[:cut] + second_genes[cut:])
    child_two = Chromosome(second_genes[:cut] + first_genes[cut:])
    return child_one, child_two
