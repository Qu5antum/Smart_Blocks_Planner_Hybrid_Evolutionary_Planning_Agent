"""Focused tests for the legality-aware Hybrid GA planner."""

import pytest

from environment import Action, State, simulate
from evolution import Chromosome
from planners.hybrid_planner import HybridPlanner, decode_chromosome
from planners.result import PlanningResult


def states():
    return (
        State({"A": State.TABLE, "B": State.TABLE}),
        State({"A": "B", "B": State.TABLE}),
    )


def test_result_type_and_zero_generation_accounting():
    initial, goal = states()
    result = HybridPlanner(max_generations=0, seed=7).solve(initial, goal)
    assert isinstance(result, PlanningResult)
    assert result.success is False
    assert result.plan == []
    assert result.explored_states == 0
    assert result.fitness_history == []


def test_state_aware_decoding_is_deterministic_and_legal():
    initial, goal = states()
    chromosome = Chromosome([0, 1])
    first = decode_chromosome(chromosome, initial, goal)
    second = decode_chromosome(Chromosome([0, 1]), initial, goal)
    assert first.plan == [Action("PICKUP", "A"), Action("STACK", "A", "B")]
    assert first.plan == second.plan
    assert first.invalid_actions == []
    assert first.final_state.is_goal(goal)
    assert simulate(initial, first.plan, goal, strict=True).success


def test_same_gene_can_map_to_different_actions_after_state_changes():
    initial = State({"A": State.TABLE, "B": State.TABLE})
    goal = State({"A": State.HAND, "B": State.TABLE})
    evaluation = decode_chromosome(Chromosome([0]), initial, goal)
    assert evaluation.plan == [Action("PICKUP", "A")]

    held = State({"A": State.HAND, "B": State.TABLE})
    held_goal = State({"A": State.TABLE, "B": State.TABLE})
    evaluation_after_change = decode_chromosome(Chromosome([0]), held, held_goal)
    assert evaluation_after_change.plan == [Action("PUTDOWN", "A")]


def test_hybrid_evaluation_has_zero_invalid_actions_and_strict_goal_validation():
    initial, goal = states()
    evaluation = decode_chromosome(Chromosome([0, 1, 99]), initial, goal)
    assert evaluation.invalid_actions == []
    assert evaluation.goal_reached is True
    result = HybridPlanner(
        population_size=10, max_generations=10, chromosome_length=2, seed=1
    ).solve(initial, goal)
    if result.success:
        checked = simulate(initial, result.plan, goal, strict=True)
        assert checked.success
        assert checked.invalid_actions == []


def test_seed_reproducibility_and_generation_accounting():
    initial, goal = states()
    kwargs = dict(population_size=8, max_generations=3, chromosome_length=4,
                  mutation_rate=0.2, crossover_rate=0.7, seed=13)
    first = HybridPlanner(**kwargs).solve(initial, goal)
    second = HybridPlanner(**kwargs).solve(initial, goal)
    assert first.plan == second.plan
    assert first.fitness_history == second.fitness_history
    assert first.explored_states == second.explored_states
    assert first.explored_states <= kwargs["population_size"] * kwargs["max_generations"]
    assert initial.key() == (("A", "TABLE"), ("B", "TABLE"))
    assert goal.key() == (("A", "B"), ("B", "TABLE"))


def test_small_solving_scenario_without_optimality_assumption():
    initial = State({"A": State.TABLE, "B": State.TABLE})
    goal = State({"A": State.TABLE, "B": State.TABLE})
    result = HybridPlanner(
        population_size=1, max_generations=2, chromosome_length=1,
        mutation_rate=0, crossover_rate=0, tournament_size=1, seed=1,
    ).solve(initial, goal)
    assert result.success is True
    assert simulate(initial, result.plan, goal, strict=True).success


@pytest.mark.parametrize(
    "kwargs",
    [
        {"population_size": 0},
        {"max_generations": -1},
        {"chromosome_length": -1},
        {"mutation_rate": 1.1},
        {"crossover_rate": -0.1},
        {"elitism": -1},
        {"tournament_size": 0},
        {"tournament_size": 2, "population_size": 1},
        {"time_limit": 0},
    ],
)
def test_parameter_validation(kwargs):
    with pytest.raises((TypeError, ValueError)):
        HybridPlanner(**kwargs)


def test_input_validation():
    initial, goal = states()
    with pytest.raises(TypeError):
        HybridPlanner(max_generations=0).solve(initial.blocks, goal)  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        HybridPlanner(max_generations=0).solve(initial, State({"A": State.TABLE}))
