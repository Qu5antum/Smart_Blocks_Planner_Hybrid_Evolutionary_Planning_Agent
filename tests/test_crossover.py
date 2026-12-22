import random

import pytest

from evolution import Chromosome, single_point_crossover


def test_single_point_crossover_creates_two_children() -> None:
    first = Chromosome([1, 1, 1, 1, 1])
    second = Chromosome([2, 2, 2, 2, 2])

    child_one, child_two = single_point_crossover(
        first,
        second,
        crossover_rate=1.0,
        rng=random.Random(7),
    )

    assert len(child_one) == len(first)
    assert len(child_two) == len(second)
    assert child_one.genes != first.genes
    assert child_two.genes != second.genes
    assert set(child_one.genes) == {1, 2}
    assert set(child_two.genes) == {1, 2}


def test_crossover_rate_zero_returns_independent_parent_copies() -> None:
    first = Chromosome([1, 2, 3])
    second = Chromosome([4, 5, 6])

    child_one, child_two = single_point_crossover(
        first,
        second,
        crossover_rate=0.0,
        rng=random.Random(7),
    )
    child_one.genes[0] = 99
    child_two.genes[0] = 88

    assert first.genes == [1, 2, 3]
    assert second.genes == [4, 5, 6]
    assert child_one.genes == [99, 2, 3]
    assert child_two.genes == [88, 5, 6]


def test_short_chromosomes_are_copied_without_crossover() -> None:
    first = Chromosome([1])
    second = Chromosome([2])

    child_one, child_two = single_point_crossover(
        first,
        second,
        crossover_rate=1.0,
        rng=random.Random(7),
    )

    assert child_one.genes == [1]
    assert child_two.genes == [2]
    assert child_one is not first
    assert child_two is not second


def test_crossover_rejects_different_parent_lengths() -> None:
    with pytest.raises(ValueError, match="same chromosome length"):
        single_point_crossover(Chromosome([1]), Chromosome([1, 2]))


def test_crossover_validates_rate() -> None:
    first = Chromosome([1, 2])
    second = Chromosome([3, 4])

    with pytest.raises(ValueError, match="between 0 and 1"):
        single_point_crossover(first, second, crossover_rate=1.1)
