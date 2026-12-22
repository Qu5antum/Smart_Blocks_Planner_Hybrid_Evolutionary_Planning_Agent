"""Unit tests for 2D block visualization and performance charts."""

from __future__ import annotations

from matplotlib.figure import Figure
import pytest

from environment import Action, InvalidActionError, InvalidStateError, State
from experiments.metrics import AggregateMetrics
from visualization.dashboard import (
    build_state_from_supports,
    compute_step_states,
    get_available_planners,
)
from visualization.renderer import (
    extract_stacks,
    plot_fitness_history,
    plot_metric_comparison,
    render_state,
)


def test_extract_stacks_orders_table_bases_and_tracks_held_block() -> None:
    state = State(
        {
            "C": State.TABLE,
            "A": "C",
            "B": State.TABLE,
            "D": State.HAND,
        }
    )

    stacks, held = extract_stacks(state)

    assert stacks == [["B"], ["C", "A"]]
    assert held == "D"


def test_render_state_handles_all_table_single_tower_and_held_block() -> None:
    states = [
        State({"A": State.TABLE, "B": State.TABLE, "C": State.TABLE}),
        State({"A": "B", "B": "C", "C": State.TABLE}),
        State({"A": State.HAND, "B": "C", "C": State.TABLE}),
    ]

    for idx, state in enumerate(states):
        fig = render_state(state, title=f"State {idx}", highlight_block="A")
        assert isinstance(fig, Figure)
        assert len(fig.axes) == 1
        # Ensure drawing succeeds with Matplotlib's Agg canvas
        fig.canvas.draw()


def test_plot_fitness_history_handles_empty_and_populated_curves() -> None:
    empty_fig = plot_fitness_history({})
    assert isinstance(empty_fig, Figure)
    empty_fig.canvas.draw()

    fig = plot_fitness_history(
        {
            "Genetic Algorithm": [-10.0, 15.0, 40.0],
            "Hybrid Genetic Algorithm": [20.0, 60.0, 1036.0],
        }
    )
    assert isinstance(fig, Figure)
    assert len(fig.axes[0].lines) == 2
    fig.canvas.draw()


def test_plot_metric_comparison_handles_missing_plan_lengths() -> None:
    aggregates = [
        AggregateMetrics(
            scenario_name="Scenario 1 — Easy",
            algorithm="BFS",
            total_runs=1,
            successful_runs=1,
            goal_achievement_rate=1.0,
            valid_plan_rate=1.0,
            avg_execution_time=0.002,
            avg_plan_length=4.0,
            best_plan_length=4,
            avg_explored_states=15.0,
            avg_evaluated_chromosomes=0.0,
            avg_generations=0.0,
            avg_invalid_actions=0.0,
        ),
        AggregateMetrics(
            scenario_name="Scenario 1 — Easy",
            algorithm="Genetic Algorithm",
            total_runs=5,
            successful_runs=0,
            goal_achievement_rate=0.0,
            valid_plan_rate=0.2,
            avg_execution_time=0.05,
            avg_plan_length=None,
            best_plan_length=None,
            avg_explored_states=0.0,
            avg_evaluated_chromosomes=1000.0,
            avg_generations=50.0,
            avg_invalid_actions=3.4,
        ),
    ]

    fig = plot_metric_comparison(
        aggregates,
        metric_attr="avg_plan_length",
        ylabel="Actions",
        title="Plan Length Comparison",
    )
    assert isinstance(fig, Figure)
    fig.canvas.draw()


def test_build_state_from_supports_validates_rules() -> None:
    valid = build_state_from_supports({"A": "B", "B": State.TABLE})
    assert valid.support_of("A") == "B"

    # Circular support A -> B -> A must be rejected by environment.State
    with pytest.raises(InvalidStateError):
        build_state_from_supports({"A": "B", "B": "A"})


def test_compute_step_states_strict_and_non_strict() -> None:
    initial = State({"A": State.TABLE, "B": State.TABLE})
    valid_plan = [Action("PICKUP", "A"), Action("STACK", "A", "B")]

    states, records = compute_step_states(initial, valid_plan, strict=True)
    assert len(states) == 3
    assert states[0].key() == initial.key()
    assert states[1].held_block() == "A"
    assert states[2].support_of("A") == "B"
    assert all(was_legal for _, was_legal in records)

    # Illegal first action raises in strict mode
    bad_plan = [Action("STACK", "A", "B"), Action("PICKUP", "A")]
    with pytest.raises(InvalidActionError):
        compute_step_states(initial, bad_plan, strict=True)

    # Non-strict mode keeps state unchanged on illegal action and continues
    states_ns, records_ns = compute_step_states(initial, bad_plan, strict=False)
    assert len(states_ns) == 3
    assert records_ns[0][1] is False
    assert records_ns[1][1] is True
    assert states_ns[1].key() == initial.key()
    assert states_ns[2].held_block() == "A"


def test_get_available_planners_returns_all_three_algorithms() -> None:
    planners, is_real = get_available_planners()
    assert set(planners) == {"BFS", "Genetic Algorithm", "Hybrid Genetic Algorithm"}
    assert set(is_real) == set(planners)
    assert all(is_real.values())


def test_streamlit_app_renders_without_exception() -> None:
    from pathlib import Path
    from streamlit.testing.v1 import AppTest

    app_path = Path(__file__).resolve().parent.parent / "app.py"
    at = AppTest.from_file(app_path, default_timeout=15)
    at.run()
    assert not at.exception
    assert len(at.title) == 1
    assert at.title[0].value == "Smart Blocks Planner"

    # Trigger "Start Planning" in sidebar and verify no exceptions occur
    start_btn = next(b for b in at.sidebar.button if b.label == "Planlamayı Başlat")
    start_btn.click().run()
    assert not at.exception
