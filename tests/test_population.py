import random

import pytest

from evolution import Chromosome, Population


def test_random_population_has_requested_size_and_reproducible_genes() -> None:
    first = Population.random(
        size=4,
        chromosome_length=5,
        action_count=6,
        rng=random.Random(10),
    )
    second = Population.random(
        size=4,
        chromosome_length=5,
        action_count=6,
        rng=random.Random(10),
    )

    assert len(first) == 4
    assert [item.genes for item in first.chromosomes] == [
        item.genes for item in second.chromosomes
    ]


def test_evaluate_stores_fitness_for_every_chromosome() -> None:
    population = Population([Chromosome([0]), Chromosome([1, 2])])

    population.evaluate(lambda chromosome: len(chromosome.genes) * 10)

    assert [item.fitness for item in population.chromosomes] == [10.0, 20.0]


def test_sort_and_best_return_highest_fitness_first() -> None:
    population = Population([Chromosome([0]), Chromosome([1]), Chromosome([2])])
    population.evaluate(lambda chromosome: chromosome.genes[0])

    population.sort_by_fitness()

    assert [item.genes[0] for item in population.chromosomes] == [2, 1, 0]
    assert population.best.genes == [2]


def test_elites_are_sorted_and_independent_copies() -> None:
    population = Population([Chromosome([0]), Chromosome([1]), Chromosome([2])])
    population.evaluate(lambda chromosome: chromosome.genes[0])

    elites = population.elites(2)
    elites[0].genes[0] = 99
    elites[0].fitness = -1

    assert [item.genes for item in elites] == [[99], [1]]
    assert population.best.genes == [2]
    assert population.best.fitness == 2.0


def test_population_rejects_invalid_members() -> None:
    with pytest.raises(TypeError, match="Chromosome"):
        Population(["not a chromosome"])  # type: ignore[list-item]


def test_population_requires_evaluation_before_ordering() -> None:
    population = Population([Chromosome([0])])

    with pytest.raises(ValueError, match="evaluated"):
        population.sort_by_fitness()
    with pytest.raises(ValueError, match="evaluated"):
        _ = population.best
    with pytest.raises(ValueError, match="evaluated"):
        population.elites(1)


def test_empty_population_has_no_best_and_zero_elites() -> None:
    population = Population()

    with pytest.raises(ValueError, match="empty population"):
        _ = population.best
    assert population.elites(0) == []
