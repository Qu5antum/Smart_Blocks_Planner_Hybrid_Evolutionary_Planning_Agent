"""Mutation operators for the evolutionary planners."""

from __future__ import annotations

import random

from .chromosome import Chromosome


def mutate(
    chromosome: Chromosome,
    action_count: int,
    mutation_rate: float = 0.10,
    rng: random.Random | None = None,
) -> Chromosome:
    """Return a mutated copy with valid action IDs.

    Each gene is considered independently.  When mutation occurs and more than
    one action exists, the replacement is guaranteed to differ from the old
    gene.  Mutation invalidates evaluation metadata because the candidate has
    changed and must be evaluated again.
    """
    if not isinstance(chromosome, Chromosome):
        raise TypeError("chromosome must be a Chromosome instance")
    if isinstance(action_count, bool) or not isinstance(action_count, int):
        raise TypeError("action_count must be an integer")
    if action_count < 0:
        raise ValueError("action_count must be non-negative")
    if isinstance(mutation_rate, bool) or not isinstance(mutation_rate, (int, float)):
        raise TypeError("mutation_rate must be a number")
    if not 0.0 <= mutation_rate <= 1.0:
        raise ValueError("mutation_rate must be between 0 and 1")
    if rng is not None and not isinstance(rng, random.Random):
        raise TypeError("rng must be an instance of random.Random or None")
    if chromosome.genes and action_count == 0:
        raise ValueError("a non-empty chromosome needs at least one action")
    if any(gene >= action_count for gene in chromosome.genes):
        raise ValueError("chromosome contains a gene outside the action library")

    generator = rng if rng is not None else random.Random()
    mutated_genes = list(chromosome.genes)

    for index, gene in enumerate(mutated_genes):
        if generator.random() >= mutation_rate or action_count <= 1:
            continue
        offset = generator.randrange(1, action_count)
        mutated_genes[index] = (gene + offset) % action_count

    return Chromosome(mutated_genes)
