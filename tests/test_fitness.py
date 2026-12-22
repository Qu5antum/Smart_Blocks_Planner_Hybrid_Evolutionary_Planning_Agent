import pytest

from environment import Action, State
from evolution import Chromosome, calculate_fitness, evaluate_chromosome, goal_progress


@pytest.fixture
def two_block_problem() -> tuple[State, State]:
    initial = State({"A": State.TABLE, "B": State.TABLE})
    goal = State({"A": "B", "B": State.TABLE})
    return initial, goal


def test_goal_progress_counts_complete_support_matches() -> None:
    state = State({"A": "B", "B": State.TABLE, "C": State.TABLE})
    goal = State({"A": "B", "B": State.TABLE, "C": "TABLE"})

    assert goal_progress(state, goal) == 3


def test_fitness_formula_rewards_goal_and_penalizes_invalid_actions() -> None:
    score = calculate_fitness(
        goal_reached=True,
        goal_progress_count=2,
        plan_length=3,
        invalid_actions=1,
    )

    assert score == 1029.0


def test_unconstrained_evaluation_counts_invalid_action_and_continues(
    two_block_problem: tuple[State, State],
) -> None:
    initial, goal = two_block_problem
    library = [
        Action("STACK", "A", "B"),  # invalid: A is not held
        Action("PICKUP", "A"),
        Action("STACK", "A", "B"),
    ]
    chromosome = Chromosome([0, 1, 2])

    evaluation = evaluate_chromosome(chromosome, library, initial, goal)

    assert evaluation.goal_reached
    assert evaluation.invalid_actions == [library[0]]
    assert evaluation.executed_actions == [library[1], library[2]]
    assert evaluation.final_state.is_goal(goal)
    assert chromosome.invalid_actions == 1
    assert chromosome.fitness == evaluation.fitness
    assert initial.key() == (("A", "TABLE"), ("B", "TABLE"))


def test_evaluation_returns_proposed_plan_including_invalid_actions(
    two_block_problem: tuple[State, State],
) -> None:
    initial, goal = two_block_problem
    library = [Action("PICKUP", "A")]

    evaluation = evaluate_chromosome(Chromosome([0]), library, initial, goal)

    assert evaluation.plan == library
    assert evaluation.executed_actions == library
    assert evaluation.plan_length == 1
    assert not evaluation.goal_reached


def test_evaluation_rejects_out_of_range_gene(two_block_problem: tuple[State, State]) -> None:
    initial, goal = two_block_problem

    with pytest.raises(ValueError, match="outside action library"):
        evaluate_chromosome(
            Chromosome([1]),
            [Action("PICKUP", "A")],
            initial,
            goal,
        )


def test_goal_progress_rejects_different_block_sets() -> None:
    state = State({"A": State.TABLE})
    goal = State({"A": State.TABLE, "B": State.TABLE})

    with pytest.raises(ValueError, match="same blocks"):
        goal_progress(state, goal)
