import random

import pytest

from evolution.chromosome import Chromosome


def test_random_chromosome_has_requested_length_and_valid_genes() -> None:
    chromosome = Chromosome.random(length=20, action_count=7, rng=random.Random(42))

    assert len(chromosome) == 20
    assert all(0 <= gene < 7 for gene in chromosome.genes)
    assert chromosome.fitness is None
    assert chromosome.invalid_actions == 0


def test_random_chromosome_is_reproducible_with_same_rng_seed() -> None:
    first = Chromosome.random(length=8, action_count=5, rng=random.Random(123))
    second = Chromosome.random(length=8, action_count=5, rng=random.Random(123))

    assert first.genes == second.genes


def test_copy_does_not_share_genes_or_evaluation_metadata() -> None:
    original = Chromosome([1, 2, 3], fitness=12.5, invalid_actions=2)
    copied = original.copy()

    copied.genes[0] = 99
    copied.fitness = 20.0
    copied.invalid_actions = 0

    assert original.genes == [1, 2, 3]
    assert original.fitness == 12.5
    assert original.invalid_actions == 2


def test_constructor_detaches_input_list() -> None:
    genes = [0, 1]
    chromosome = Chromosome(genes)

    genes.append(2)

    assert chromosome.genes == [0, 1]


@pytest.mark.parametrize(
    ("genes", "exception"),
    [
        ([-1], ValueError),
        ([True], TypeError),
        (["1"], TypeError),
    ],
)
def test_constructor_rejects_invalid_genes(genes: list[object], exception: type[Exception]) -> None:
    with pytest.raises(exception):
        Chromosome(genes)  # type: ignore[arg-type]


def test_random_rejects_non_empty_chromosome_without_actions() -> None:
    with pytest.raises(ValueError, match="at least one action"):
        Chromosome.random(length=1, action_count=0, rng=random.Random(1))


def test_empty_chromosome_is_supported() -> None:
    chromosome = Chromosome.random(length=0, action_count=0, rng=random.Random(1))

    assert chromosome.genes == []
    assert len(chromosome) == 0
