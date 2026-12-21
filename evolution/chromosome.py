"""Chromosome representation used by the evolutionary planners."""

from __future__ import annotations

from dataclasses import dataclass
import random
from typing import Iterator


@dataclass
class Chromosome:
    """A candidate plan represented by integer action identifiers.

    The action library is owned by the planner, so this class stores only the
    integer genes.  ``fitness`` and ``invalid_actions`` are evaluation metadata
    and are intentionally not used when comparing or mutating genes.
    """

    genes: list[int]
    fitness: float | None = None
    invalid_actions: int = 0

    def __post_init__(self) -> None:
        """Validate and detach the supplied gene sequence."""
        if not isinstance(self.genes, list):
            self.genes = list(self.genes)

        if any(isinstance(gene, bool) or not isinstance(gene, int) for gene in self.genes):
            raise TypeError("Chromosome genes must be integers")
        if any(gene < 0 for gene in self.genes):
            raise ValueError("Chromosome genes must be non-negative")
        if self.fitness is not None and not isinstance(self.fitness, (int, float)):
            raise TypeError("Chromosome fitness must be a number or None")
        if isinstance(self.invalid_actions, bool) or not isinstance(self.invalid_actions, int):
            raise TypeError("invalid_actions must be an integer")
        if self.invalid_actions < 0:
            raise ValueError("invalid_actions must be non-negative")

        # Do not retain a caller-owned list that could mutate this chromosome.
        self.genes = list(self.genes)

    @classmethod
    def random(
        cls,
        length: int,
        action_count: int,
        rng: random.Random | None = None,
    ) -> Chromosome:
        """Create a random chromosome with genes in ``[0, action_count)``.

        ``rng`` may be supplied by a planner to make runs reproducible.  A
        zero-length chromosome is valid even when ``action_count`` is zero;
        non-empty chromosomes require at least one available action.
        """
        if isinstance(length, bool) or not isinstance(length, int):
            raise TypeError("length must be an integer")
        if length < 0:
            raise ValueError("length must be non-negative")
        if isinstance(action_count, bool) or not isinstance(action_count, int):
            raise TypeError("action_count must be an integer")
        if action_count < 0:
            raise ValueError("action_count must be non-negative")
        if length > 0 and action_count == 0:
            raise ValueError("a non-empty chromosome needs at least one action")
        if rng is not None and not isinstance(rng, random.Random):
            raise TypeError("rng must be an instance of random.Random or None")

        generator = rng if rng is not None else random.Random()
        genes = [generator.randrange(action_count) for _ in range(length)]
        return cls(genes=genes)

    def copy(self) -> Chromosome:
        """Return an independent copy, including evaluation metadata."""
        return type(self)(
            genes=list(self.genes),
            fitness=self.fitness,
            invalid_actions=self.invalid_actions,
        )

    def __len__(self) -> int:
        """Return the number of genes in the chromosome."""
        return len(self.genes)

    def __iter__(self) -> Iterator[int]:
        """Iterate over gene values in their execution order."""
        return iter(self.genes)
