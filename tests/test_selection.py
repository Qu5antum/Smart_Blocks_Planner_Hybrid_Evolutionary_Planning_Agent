import random

import pytest

from evolution import Chromosome, Population, tournament_select


def make_population() -> Population:
    population = Population([Chromosome([0]), Chromosome([1]), Chromosome([2])])
    population.evaluate(lambda chromosome: chromosome.genes[0] * 10)
    return population


def test_tournament_selection_returns_fittest_candidate_in_tournament() -> None:
    population = make_population()

    selected = tournament_select(
        population,
        tournament_size=3,
        rng=random.Random(5),
    )

    assert selected.genes == [2]
    assert selected.fitness == 20.0


def test_tournament_selection_returns_independent_copy() -> None:
    population = make_population()

    selected = tournament_select(
        population,
        tournament_size=1,
        rng=random.Random(5),
    )
    selected.genes[0] = 99
    selected.fitness = -1

    assert all(chromosome.genes[0] != 99 for chromosome in population.chromosomes)
    assert all(chromosome.fitness >= 0 for chromosome in population.chromosomes)


def test_tournament_selection_is_reproducible_with_same_rng_seed() -> None:
    first = tournament_select(make_population(), 2, random.Random(17))
    second = tournament_select(make_population(), 2, random.Random(17))

    assert first.genes == second.genes
    assert first.fitness == second.fitness


def test_selection_rejects_empty_or_unevaluated_population() -> None:
    with pytest.raises(ValueError, match="empty population"):
        tournament_select(Population(), rng=random.Random(1))

    with pytest.raises(ValueError, match="evaluated"):
        tournament_select(
            Population([Chromosome([0])]),
            tournament_size=1,
            rng=random.Random(1),
        )


def test_selection_rejects_invalid_tournament_size() -> None:
    population = make_population()

    with pytest.raises(ValueError, match="positive"):
        tournament_select(population, tournament_size=0)
    with pytest.raises(ValueError, match="cannot exceed"):
        tournament_select(population, tournament_size=4)
