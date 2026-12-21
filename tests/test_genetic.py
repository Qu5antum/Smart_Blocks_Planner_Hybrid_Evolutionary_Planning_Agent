from environment import Action, State
from planners import GeneticPlanner, PlanningResult


def test_action_library_is_deterministic_and_excludes_self_stack() -> None:
    library = GeneticPlanner.build_action_library(["C", "A", "B"])

    assert library[:3] == [
        Action("PICKUP", "A"),
        Action("PICKUP", "B"),
        Action("PICKUP", "C"),
    ]
    assert all(
        not (action.name in {"STACK", "UNSTACK"} and action.block == action.target)
        for action in library
    )


def test_genetic_planner_returns_shared_result_and_does_not_mutate_inputs() -> None:
    initial = State({"A": State.TABLE, "B": State.TABLE})
    goal = State({"A": "B", "B": State.TABLE})
    initial_key = initial.key()
    goal_key = goal.key()

    result = GeneticPlanner(
        population_size=8,
        max_generations=3,
        chromosome_length=4,
        seed=42,
    ).solve(initial, goal)

    assert isinstance(result, PlanningResult)
    assert isinstance(result.success, bool)
    assert 8 <= result.explored_states <= 8 * 3
    assert 1 <= len(result.fitness_history) <= 3
    assert result.seed == 42
    assert result.parameters["population_size"] == 8
    assert initial.key() == initial_key
    assert goal.key() == goal_key


def test_zero_generation_limit_returns_failure_without_evaluating() -> None:
    initial = State({"A": State.TABLE, "B": State.TABLE})
    goal = State({"A": "B", "B": State.TABLE})

    result = GeneticPlanner(
        population_size=4,
        max_generations=0,
        chromosome_length=2,
        seed=1,
    ).solve(initial, goal)

    assert result.success is False
    assert result.plan == []
    assert result.explored_states == 0
    assert result.fitness_history == []


def test_planner_rejects_invalid_tournament_configuration() -> None:
    try:
        GeneticPlanner(population_size=2, tournament_size=3)
    except ValueError as error:
        assert "tournament_size" in str(error)
    else:
        raise AssertionError("expected invalid tournament configuration to fail")
