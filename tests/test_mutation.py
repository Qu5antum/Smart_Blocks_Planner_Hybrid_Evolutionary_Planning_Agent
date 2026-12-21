import random

import pytest

from evolution import Chromosome, mutate


def test_full_mutation_changes_genes_to_valid_different_ids() -> None:
    original = Chromosome([0, 1, 2], fitness=10.0, invalid_actions=1)

    mutated = mutate(
        original,
        action_count=4,
        mutation_rate=1.0,
        rng=random.Random(4),
    )

    assert mutated.genes != original.genes
    assert all(0 <= gene < 4 for gene in mutated.genes)
    assert all(new != old for new, old in zip(mutated.genes, original.genes))
    assert mutated.fitness is None
    assert mutated.invalid_actions == 0
    assert original.genes == [0, 1, 2]
    assert original.fitness == 10.0
    assert original.invalid_actions == 1


def test_zero_mutation_rate_returns_independent_unchanged_copy() -> None:
    original = Chromosome([0, 1], fitness=5.0, invalid_actions=2)

    mutated = mutate(
        original,
        action_count=3,
        mutation_rate=0.0,
        rng=random.Random(4),
    )

    mutated.genes[0] = 99
    assert original.genes == [0, 1]
    assert mutated.genes == [99, 1]
    assert mutated.fitness is None
    assert mutated.invalid_actions == 0


def test_mutation_is_reproducible_with_same_rng_seed() -> None:
    first = mutate(Chromosome([0, 1, 2]), 5, 0.5, random.Random(12))
    second = mutate(Chromosome([0, 1, 2]), 5, 0.5, random.Random(12))

    assert first.genes == second.genes


def test_single_action_library_keeps_genes_valid() -> None:
    mutated = mutate(
        Chromosome([0, 0]),
        action_count=1,
        mutation_rate=1.0,
        rng=random.Random(4),
    )

    assert mutated.genes == [0, 0]


def test_empty_chromosome_supports_empty_action_library() -> None:
    mutated = mutate(Chromosome([]), action_count=0, mutation_rate=1.0)

    assert mutated.genes == []


def test_mutation_rejects_invalid_parameters() -> None:
    chromosome = Chromosome([0])

    with pytest.raises(ValueError, match="between 0 and 1"):
        mutate(chromosome, action_count=2, mutation_rate=1.1)
    with pytest.raises(ValueError, match="at least one action"):
        mutate(chromosome, action_count=0)
    with pytest.raises(ValueError, match="outside the action library"):
        mutate(Chromosome([2]), action_count=2)
