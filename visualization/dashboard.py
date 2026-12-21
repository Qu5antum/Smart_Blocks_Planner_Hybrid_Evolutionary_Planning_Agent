"""Interactive Streamlit dashboard for Smart Blocks Planner.

Integrates the shared ``environment`` symbolic model, the ``experiments``
benchmarking pipeline, and the 2D Matplotlib ``renderer`` into a clean UI.
Planner execution time is always measured directly around ``planner.solve``
before any Streamlit or Matplotlib rendering occurs.
"""

from __future__ import annotations

import time
from typing import Any, Sequence

import pandas as pd
import streamlit as st

from environment import (
    Action,
    InvalidStateError,
    State,
    apply_action,
    is_legal,
)
from experiments.benchmark import (
    ALGORITHM_BFS,
    ALGORITHM_GA,
    ALGORITHM_HYBRID_GA,
    DEFAULT_SEEDS,
    PlannerFactory,
    Scenario,
    build_demo_planners,
    discover_planners,
    get_default_scenarios,
    run_benchmark,
)
from experiments.metrics import RunMetrics, evaluate_run
from visualization.renderer import (
    plot_fitness_history,
    plot_metric_comparison,
    render_state,
)

ALL_ALGORITHMS: tuple[str, ...] = (
    ALGORITHM_BFS,
    ALGORITHM_GA,
    ALGORITHM_HYBRID_GA,
)


def build_state_from_supports(supports: dict[str, str]) -> State:
    """Validate and construct a ``State`` from a user-selected support map."""
    return State(dict(supports))


def compute_step_states(
    initial_state: State,
    plan: Sequence[Action],
    *,
    strict: bool = True,
) -> tuple[list[State], list[tuple[Action, bool]]]:
    """Compute the sequence of states reached as ``plan`` executes step by step.

    Returns ``(states, step_records)`` where ``states[0]`` is a copy of
    ``initial_state`` and ``states[i + 1]`` is the state after ``plan[i]``.
    In non-strict mode (for Unconstrained GA inspection), illegal actions leave
    the state unchanged and are marked ``False`` in ``step_records``.
    """
    current = initial_state.copy()
    states: list[State] = [current]
    step_records: list[tuple[Action, bool]] = []

    for action in plan:
        if is_legal(current, action):
            current = apply_action(current, action)
            step_records.append((action, True))
        else:
            if strict:
                # Raise the exact environment InvalidActionError via apply_action.
                apply_action(current, action)
            step_records.append((action, False))
        states.append(current)

    return states, step_records


def get_available_planners() -> tuple[dict[str, PlannerFactory], dict[str, bool]]:
    """Return planner factories for all three algorithms and whether each is real.

    Real planners from ``planners/`` are used automatically whenever available.
    Missing slots fall back to ``DemoPlanner`` so the dashboard remains usable
    while teammates complete their branches.
    """
    real_planners = discover_planners()
    demo_planners = build_demo_planners()

    planners: dict[str, PlannerFactory] = {}
    is_real: dict[str, bool] = {}
    for algo in ALL_ALGORITHMS:
        if algo in real_planners:
            planners[algo] = real_planners[algo]
            is_real[algo] = True
        else:
            planners[algo] = demo_planners[algo]
            is_real[algo] = False
    return planners, is_real


def _init_session_state() -> None:
    defaults: dict[str, Any] = {
        "last_plan_metrics": None,
        "last_plan_states": None,
        "last_step_records": None,
        "last_initial_state": None,
        "last_goal_state": None,
        "last_algorithm": None,
        "current_step": 0,
        "run_seed": 42,
        "benchmark_report": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def _render_custom_state_builder(
    prefix: str, block_names: list[str], default_supports: dict[str, str]
) -> tuple[State | None, str | None]:
    """Render dropdowns for each block's support and validate via ``State``."""
    options = [State.TABLE] + block_names
    supports: dict[str, str] = {}
    cols = st.columns(len(block_names))
    for col, block in zip(cols, block_names):
        valid_choices = [opt for opt in options if opt != block]
        default_val = default_supports.get(block, State.TABLE)
        default_idx = (
            valid_choices.index(default_val) if default_val in valid_choices else 0
        )
        with col:
            supports[block] = st.selectbox(
                f"Block {block} on",
                valid_choices,
                index=default_idx,
                key=f"{prefix}_{block}",
            )

    try:
        return build_state_from_supports(supports), None
    except InvalidStateError as exc:
        return None, str(exc)


def _execute_single_planner(
    scenario_name: str,
    algorithm: str,
    planner_factory: PlannerFactory,
    initial_state: State,
    goal_state: State,
    seed: int,
    ga_params: dict[str, Any],
) -> None:
    """Run one planner, verify its result, and store step states in session_state."""
    planner = planner_factory(None if algorithm == ALGORITHM_BFS else seed, ga_params)
    t0 = time.perf_counter()
    result = planner.solve(initial_state.copy(), goal_state.copy())
    elapsed = time.perf_counter() - t0

    metrics = evaluate_run(
        scenario_name,
        algorithm,
        initial_state,
        goal_state,
        result,
        seed=None if algorithm == ALGORITHM_BFS else seed,
        measured_time=elapsed,
    )
    plan = list(getattr(result, "plan", []) or [])
    strict_mode = algorithm != ALGORITHM_GA
    states, step_records = compute_step_states(
        initial_state, plan, strict=strict_mode
    )

    st.session_state.last_plan_metrics = metrics
    st.session_state.last_plan_states = states
    st.session_state.last_step_records = step_records
    st.session_state.last_initial_state = initial_state.copy()
    st.session_state.last_goal_state = goal_state.copy()
    st.session_state.last_algorithm = algorithm
    st.session_state.current_step = 0


def _render_interactive_tab(
    scenarios: list[Scenario],
    planners: dict[str, PlannerFactory],
    is_real: dict[str, bool],
) -> None:
    """Render Tab 1: Problem Configuration, 2D Blocks, Step Execution, Evolution."""
    st.sidebar.header("1. Problem Configuration")
    config_mode = st.sidebar.radio(
        "Configuration Mode",
        ["Preset Scenario", "Custom State"],
        horizontal=True,
    )

    initial_state: State | None = None
    goal_state: State | None = None
    scenario_name = "Custom Problem"

    if config_mode == "Preset Scenario":
        scenario_names = [s.name for s in scenarios]
        selected_name = st.sidebar.selectbox("Benchmark Scenario", scenario_names)
        selected_scenario = next(s for s in scenarios if s.name == selected_name)
        initial_state = selected_scenario.initial_state
        goal_state = selected_scenario.goal_state
        scenario_name = selected_scenario.name
        st.sidebar.caption(selected_scenario.description)
    else:
        num_blocks = st.sidebar.slider("Number of Blocks", min_value=3, max_value=5, value=3)
        block_names = [chr(ord("A") + i) for i in range(num_blocks)]
        default_init = {b: State.TABLE for b in block_names}
        default_goal = {
            block_names[i]: (
                block_names[i + 1] if i + 1 < num_blocks else State.TABLE
            )
            for i in range(num_blocks)
        }
        st.subheader("Custom Initial & Goal Configuration")
        st.markdown("**Initial State**")
        initial_state, init_err = _render_custom_state_builder(
            "init", block_names, default_init
        )
        if init_err:
            st.error(f"Invalid Initial State: {init_err}")

        st.markdown("**Goal State**")
        goal_state, goal_err = _render_custom_state_builder(
            "goal", block_names, default_goal
        )
        if goal_err:
            st.error(f"Invalid Goal State: {goal_err}")

    st.sidebar.header("2. Planner Settings")
    algorithm = st.sidebar.selectbox("Planning Algorithm", list(ALL_ALGORITHMS))
    if not is_real[algorithm]:
        st.sidebar.info(
            f"Using placeholder DemoPlanner for **{algorithm}** until "
            f"`planners/` is merged."
        )

    ga_params: dict[str, Any] = {}
    if algorithm != ALGORITHM_BFS:
        ga_params["population_size"] = st.sidebar.slider("Population Size", 20, 200, 100, step=10)
        ga_params["max_generations"] = st.sidebar.slider("Max Generations", 10, 300, 100, step=10)
        ga_params["chromosome_length"] = st.sidebar.slider("Chromosome Length", 6, 40, 20, step=2)
        ga_params["mutation_rate"] = st.sidebar.slider("Mutation Rate", 0.01, 0.50, 0.10, step=0.01)
        ga_params["crossover_rate"] = st.sidebar.slider("Crossover Rate", 0.10, 1.00, 0.80, step=0.05)
        st.session_state.run_seed = int(
            st.sidebar.number_input(
                "Random Seed",
                min_value=0,
                max_value=99999,
                value=int(st.session_state.run_seed),
                step=1,
            )
        )

    can_run = initial_state is not None and goal_state is not None
    btn_col1, btn_col2 = st.sidebar.columns(2)
    start_clicked = btn_col1.button(
        "Start Planning", type="primary", use_container_width=True, disabled=not can_run
    )
    run_again_clicked = btn_col2.button(
        "Run Again", use_container_width=True, disabled=not can_run
    )

    if start_clicked and initial_state is not None and goal_state is not None:
        _execute_single_planner(
            scenario_name,
            algorithm,
            planners[algorithm],
            initial_state,
            goal_state,
            int(st.session_state.run_seed),
            ga_params,
        )
    elif run_again_clicked and initial_state is not None and goal_state is not None:
        if algorithm != ALGORITHM_BFS:
            st.session_state.run_seed = int(st.session_state.run_seed) + 1
        _execute_single_planner(
            scenario_name,
            algorithm,
            planners[algorithm],
            initial_state,
            goal_state,
            int(st.session_state.run_seed),
            ga_params,
        )

    if initial_state is None or goal_state is None:
        st.warning("Fix the invalid custom state above to visualize and run a planner.")
        return

    # Determine current state and highlight block for step-by-step display
    has_result = (
        st.session_state.last_plan_states is not None
        and st.session_state.last_initial_state is not None
        and st.session_state.last_initial_state.key() == initial_state.key()
        and st.session_state.last_goal_state is not None
        and st.session_state.last_goal_state.key() == goal_state.key()
    )

    if has_result:
        states: list[State] = st.session_state.last_plan_states
        step_records: list[tuple[Action, bool]] = st.session_state.last_step_records
        step_idx = min(int(st.session_state.current_step), len(states) - 1)
        current_state = states[step_idx]
        highlight_block = (
            step_records[step_idx - 1][0].block if step_idx > 0 else None
        )
    else:
        states = [initial_state]
        step_records = []
        step_idx = 0
        current_state = initial_state
        highlight_block = None

    # Section 2 — 2D Block Visualization
    st.subheader("2D Block Visualization")
    vis_c1, vis_c2, vis_c3 = st.columns(3)
    with vis_c1:
        st.pyplot(render_state(initial_state, title="Initial State"), width="stretch")
    with vis_c2:
        st.pyplot(render_state(goal_state, title="Goal State"), width="stretch")
    with vis_c3:
        st.pyplot(
            render_state(
                current_state,
                title=f"Current State (Step {step_idx}/{len(step_records)})",
                highlight_block=highlight_block,
            ),
            width="stretch",
        )

    if not has_result:
        st.info("Click **Start Planning** in the sidebar to generate and step through a plan.")
        return

    metrics: RunMetrics = st.session_state.last_plan_metrics

    # Section 5 — Plan Execution (Step-by-Step)
    st.subheader("Plan Execution Controls")
    ctrl_c1, ctrl_c2, ctrl_c3, ctrl_c4 = st.columns([1, 1, 1, 3])
    if ctrl_c1.button("Previous Step", disabled=step_idx <= 0, use_container_width=True):
        st.session_state.current_step = max(0, step_idx - 1)
        st.rerun()
    if ctrl_c2.button(
        "Next Step", disabled=step_idx >= len(step_records), use_container_width=True
    ):
        st.session_state.current_step = min(len(step_records), step_idx + 1)
        st.rerun()
    if ctrl_c3.button("Reset", use_container_width=True):
        st.session_state.current_step = 0
        st.rerun()

    with ctrl_c4:
        if step_idx == 0:
            st.markdown("**Current Action:** Initial State (press *Next Step* to begin)")
        else:
            last_action, was_legal = step_records[step_idx - 1]
            status_tag = "Legal" if was_legal else "Illegal (state unchanged)"
            st.markdown(f"**Current Action:** `{last_action}` — *{status_tag}*")

    total_steps = len(step_records)
    if total_steps > 0:
        st.progress(step_idx / total_steps, text=f"Progress: {step_idx} / {total_steps} actions")

    if current_state.is_goal(goal_state):
        st.success("Current state matches the Goal State!")
    elif not metrics.success:
        st.warning(
            f"{metrics.algorithm} finished without reaching the Goal State "
            f"(plan length: {metrics.plan_length}, invalid actions: {metrics.invalid_actions})."
        )

    # Section 3 — Evolution & Planner Information
    st.subheader("Planner & Evolution Information")
    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("Goal Reached", "Yes" if metrics.success else "No")
    m2.metric("Plan Length", str(metrics.plan_length))
    m3.metric("Execution Time", f"{metrics.execution_time * 1000:.2f} ms")
    m4.metric("Invalid Actions", str(metrics.invalid_actions))
    if metrics.fitness_history:
        m5.metric("Best Fitness", f"{metrics.fitness_history[-1]:.1f}")
    else:
        m5.metric("Explored States", str(metrics.explored_states))

    if metrics.fitness_history:
        st.pyplot(
            plot_fitness_history(
                {metrics.algorithm: metrics.fitness_history},
                title=f"Fitness Progress — {metrics.algorithm} (Seed {metrics.seed})",
            ),
            width="stretch",
        )

    with st.expander("Generated Action Sequence", expanded=False):
        if step_records:
            plan_df = pd.DataFrame(
                [
                    {
                        "Step": idx + 1,
                        "Action": str(act),
                        "Status": "Legal" if legal else "Illegal",
                        "Active": ">>>" if idx + 1 == step_idx else "",
                    }
                    for idx, (act, legal) in enumerate(step_records)
                ]
            )
            st.dataframe(plan_df, hide_index=True, width="stretch")
        else:
            st.write("Empty plan (0 actions).")


def _render_benchmark_tab(
    scenarios: list[Scenario],
    planners: dict[str, PlannerFactory],
    is_real: dict[str, bool],
) -> None:
    """Render Tab 2: Multi-Scenario Benchmark & Performance Comparison Graphs."""
    st.subheader("Experimental Benchmark Comparison")
    if not all(is_real.values()):
        missing = [name for name, real in is_real.items() if not real]
        st.info(
            "Placeholder DemoPlanner is currently active for: "
            + ", ".join(missing)
            + ". Once teammates merge `planners/`, real implementations will load automatically."
        )

    b_c1, b_c2, b_c3 = st.columns([2, 1, 1])
    selected_names = b_c1.multiselect(
        "Scenarios to Benchmark",
        [s.name for s in scenarios],
        default=[s.name for s in scenarios],
    )
    num_seeds = b_c2.slider("Evolutionary Runs (Seeds)", 1, 10, len(DEFAULT_SEEDS))
    max_gens = b_c3.slider("Max Generations (Bench)", 10, 200, 50, step=10)

    if st.button("Run Benchmark", type="primary", disabled=not selected_names):
        chosen_scenarios = [s for s in scenarios if s.name in selected_names]
        seeds = [42 + i for i in range(num_seeds)]
        with st.spinner("Running benchmark across scenarios and seeds..."):
            report = run_benchmark(
                chosen_scenarios,
                planners,
                seeds=seeds,
                parameters={"max_generations": max_gens},
            )
        st.session_state.benchmark_report = report

    report = st.session_state.benchmark_report
    if report is None:
        st.info("Click **Run Benchmark** to compare BFS, Genetic Algorithm, and Hybrid GA.")
        return

    st.markdown("### Aggregated Results Table")
    st.dataframe(pd.DataFrame(report.to_rows()), hide_index=True, width="stretch")

    st.download_button(
        label="Download Benchmark Report (JSON)",
        data=report.to_json(),
        file_name="smart_blocks_benchmark.json",
        mime="application/json",
    )

    st.markdown("### Performance Graphs")
    g1, g2 = st.columns(2)
    with g1:
        st.pyplot(
            plot_metric_comparison(
                report.aggregates,
                metric_attr="goal_achievement_rate",
                ylabel="Goal Achievement Rate (%)",
                title="Goal Achievement Rate",
                scale=100.0,
            ),
            width="stretch",
        )
    with g2:
        st.pyplot(
            plot_metric_comparison(
                report.aggregates,
                metric_attr="avg_execution_time",
                ylabel="Avg Execution Time (ms)",
                title="Execution Time Comparison",
                scale=1000.0,
            ),
            width="stretch",
        )

    g3, g4 = st.columns(2)
    with g3:
        st.pyplot(
            plot_metric_comparison(
                report.aggregates,
                metric_attr="avg_plan_length",
                ylabel="Avg Plan Length (actions)",
                title="Plan Length Comparison (Successful Runs)",
            ),
            width="stretch",
        )
    with g4:
        st.pyplot(
            plot_metric_comparison(
                report.aggregates,
                metric_attr="valid_plan_rate",
                ylabel="Valid Plan Rate (%)",
                title="Valid Plan Rate",
                scale=100.0,
            ),
            width="stretch",
        )

    # Mean fitness curves per scenario
    scenario_list = list(dict.fromkeys(a.scenario_name for a in report.aggregates))
    for sc_name in scenario_list:
        curves = {
            a.algorithm: a.mean_fitness_history
            for a in report.aggregates
            if a.scenario_name == sc_name and a.mean_fitness_history
        }
        if curves:
            st.pyplot(
                plot_fitness_history(
                    curves, title=f"Mean Fitness Over Generations — {sc_name}"
                ),
                width="stretch",
            )


def run_dashboard() -> None:
    """Entry point for the Smart Blocks Planner Streamlit application."""
    st.set_page_config(
        page_title="Smart Blocks Planner",
        layout="wide",
    )
    _init_session_state()

    st.title("Smart Blocks Planner")
    st.caption(
        "Evolutionary Automated Planning on Blocks World — "
        "Comparing Classical BFS, Unconstrained GA, and Hybrid Evolutionary-Symbolic GA"
    )

    scenarios = get_default_scenarios()
    planners, is_real = get_available_planners()

    tab_interactive, tab_benchmark = st.tabs(
        ["Interactive Planner & 2D View", "Benchmark & Comparisons"]
    )
    with tab_interactive:
        _render_interactive_tab(scenarios, planners, is_real)
    with tab_benchmark:
        _render_benchmark_tab(scenarios, planners, is_real)
