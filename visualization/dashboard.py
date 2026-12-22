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
ALGORITHM_LABELS: dict[str, str] = {
    ALGORITHM_BFS: "BFS",
    ALGORITHM_GA: "Genetik Algoritma",
    ALGORITHM_HYBRID_GA: "Hibrit Genetik Algoritma",
}


def _algorithm_label(algorithm: str) -> str:
    return ALGORITHM_LABELS.get(algorithm, algorithm)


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
    """Return the three production planner factories.

    A missing planner is an integration error, not a reason to run an
    experimental placeholder. The boolean mapping is retained for the UI and
    tests, and is always true for a valid final integration.
    """
    real_planners = discover_planners()
    missing = [algo for algo in ALL_ALGORITHMS if algo not in real_planners]
    if missing:
        raise RuntimeError(
            "Production planner integration is incomplete; missing: "
            + ", ".join(missing)
        )
    return (
        {algo: real_planners[algo] for algo in ALL_ALGORITHMS},
        {algo: True for algo in ALL_ALGORITHMS},
    )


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
                f"{block} bloğunun desteği",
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
    st.sidebar.header("1. Problem Yapılandırması")
    config_mode = st.sidebar.radio(
        "Yapılandırma Modu",
        ["Hazır Senaryo", "Özel Durum"],
        horizontal=True,
    )

    initial_state: State | None = None
    goal_state: State | None = None
    scenario_name = "Özel Problem"

    if config_mode == "Hazır Senaryo":
        scenario_names = [s.name for s in scenarios]
        selected_name = st.sidebar.selectbox("Benchmark Senaryosu", scenario_names)
        selected_scenario = next(s for s in scenarios if s.name == selected_name)
        initial_state = selected_scenario.initial_state
        goal_state = selected_scenario.goal_state
        scenario_name = selected_scenario.name
        st.sidebar.caption(selected_scenario.description)
    else:
        num_blocks = st.sidebar.slider("Blok Sayısı", min_value=3, max_value=5, value=3)
        block_names = [chr(ord("A") + i) for i in range(num_blocks)]
        default_init = {b: State.TABLE for b in block_names}
        default_goal = {
            block_names[i]: (
                block_names[i + 1] if i + 1 < num_blocks else State.TABLE
            )
            for i in range(num_blocks)
        }
        st.subheader("Özel Başlangıç ve Hedef Yapılandırması")
        st.markdown("**Başlangıç Durumu**")
        initial_state, init_err = _render_custom_state_builder(
            "init", block_names, default_init
        )
        if init_err:
            st.error(f"Geçersiz başlangıç durumu: {init_err}")

        st.markdown("**Hedef Durumu**")
        goal_state, goal_err = _render_custom_state_builder(
            "goal", block_names, default_goal
        )
        if goal_err:
            st.error(f"Geçersiz hedef durumu: {goal_err}")

    st.sidebar.header("2. Planlayıcı Ayarları")
    algorithm = st.sidebar.selectbox(
        "Planlama Algoritması",
        list(ALL_ALGORITHMS),
        format_func=_algorithm_label,
    )

    ga_params: dict[str, Any] = {}
    if algorithm != ALGORITHM_BFS:
        ga_params["population_size"] = st.sidebar.slider("Popülasyon Boyutu", 20, 200, 100, step=10)
        ga_params["max_generations"] = st.sidebar.slider("Maksimum Nesil", 10, 300, 100, step=10)
        ga_params["chromosome_length"] = st.sidebar.slider("Kromozom Uzunluğu", 6, 40, 20, step=2)
        ga_params["mutation_rate"] = st.sidebar.slider("Mutasyon Oranı", 0.01, 0.50, 0.10, step=0.01)
        ga_params["crossover_rate"] = st.sidebar.slider("Çaprazlama Oranı", 0.10, 1.00, 0.80, step=0.05)
        st.session_state.run_seed = int(
            st.sidebar.number_input(
                "Rastgele Tohum",
                min_value=0,
                max_value=99999,
                value=int(st.session_state.run_seed),
                step=1,
            )
        )

    can_run = initial_state is not None and goal_state is not None
    btn_col1, btn_col2 = st.sidebar.columns(2)
    start_clicked = btn_col1.button(
        "Planlamayı Başlat", type="primary", use_container_width=True, disabled=not can_run
    )
    run_again_clicked = btn_col2.button(
        "Tekrar Çalıştır", use_container_width=True, disabled=not can_run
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
        st.warning("Planlayıcıyı çalıştırmak ve görselleştirmek için geçersiz özel durumu düzeltin.")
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
    st.subheader("2B Blok Görselleştirmesi")
    vis_c1, vis_c2, vis_c3 = st.columns(3)
    with vis_c1:
        st.pyplot(render_state(initial_state, title="Başlangıç Durumu"), width="stretch")
    with vis_c2:
        st.pyplot(render_state(goal_state, title="Hedef Durumu"), width="stretch")
    with vis_c3:
        st.pyplot(
            render_state(
                current_state,
                title=f"Mevcut Durum (Adım {step_idx}/{len(step_records)})",
                highlight_block=highlight_block,
            ),
            width="stretch",
        )

    if not has_result:
        st.info("Bir plan oluşturmak ve adım adım ilerlemek için kenar çubuğundan **Planlamayı Başlat** düğmesine tıklayın.")
        return

    metrics: RunMetrics = st.session_state.last_plan_metrics

    # Section 5 — Plan Execution (Step-by-Step)
    st.subheader("Plan Yürütme Kontrolleri")
    ctrl_c1, ctrl_c2, ctrl_c3, ctrl_c4 = st.columns([1, 1, 1, 3])
    if ctrl_c1.button("Önceki Adım", disabled=step_idx <= 0, use_container_width=True):
        st.session_state.current_step = max(0, step_idx - 1)
        st.rerun()
    if ctrl_c2.button(
        "Sonraki Adım", disabled=step_idx >= len(step_records), use_container_width=True
    ):
        st.session_state.current_step = min(len(step_records), step_idx + 1)
        st.rerun()
    if ctrl_c3.button("Sıfırla", use_container_width=True):
        st.session_state.current_step = 0
        st.rerun()

    with ctrl_c4:
        if step_idx == 0:
            st.markdown("**Mevcut Eylem:** Başlangıç durumu (*Sonraki Adım* düğmesine basın)")
        else:
            last_action, was_legal = step_records[step_idx - 1]
            status_tag = "Geçerli" if was_legal else "Geçersiz (durum değişmedi)"
            st.markdown(f"**Mevcut Eylem:** `{last_action}` — *{status_tag}*")

    total_steps = len(step_records)
    if total_steps > 0:
        st.progress(step_idx / total_steps, text=f"İlerleme: {step_idx} / {total_steps} eylem")

    if current_state.is_goal(goal_state):
        st.success("Mevcut durum hedef durumuyla eşleşiyor!")
    elif not metrics.success:
        st.warning(
            f"{metrics.algorithm} hedef durumuna ulaşmadan tamamlandı "
            f"(plan uzunluğu: {metrics.plan_length}, geçersiz eylemler: {metrics.invalid_actions})."
        )

    # Section 3 — Evolution & Planner Information
    st.subheader("Planlayıcı ve Evrim Bilgileri")
    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("Hedefe Ulaşıldı", "Evet" if metrics.success else "Hayır")
    m2.metric("Plan Uzunluğu", str(metrics.plan_length))
    m3.metric("Çalışma Süresi", f"{metrics.execution_time * 1000:.2f} ms")
    m4.metric("Geçersiz Eylemler", str(metrics.invalid_actions))
    if metrics.fitness_history:
        m5.metric("En İyi Fitness", f"{metrics.fitness_history[-1]:.1f}")
    else:
        m5.metric("İncelenen Durumlar", str(metrics.explored_states))

    if metrics.fitness_history:
        st.pyplot(
            plot_fitness_history(
                {metrics.algorithm: metrics.fitness_history},
                title=f"Fitness İlerlemesi — {_algorithm_label(metrics.algorithm)} (Tohum {metrics.seed})",
            ),
            width="stretch",
        )

    with st.expander("Oluşturulan Eylem Dizisi", expanded=False):
        if step_records:
            plan_df = pd.DataFrame(
                [
                    {
                        "Adım": idx + 1,
                        "Eylem": str(act),
                        "Durum": "Geçerli" if legal else "Geçersiz",
                        "Aktif": ">>>" if idx + 1 == step_idx else "",
                    }
                    for idx, (act, legal) in enumerate(step_records)
                ]
            )
            st.dataframe(plan_df, hide_index=True, width="stretch")
        else:
            st.write("Boş plan (0 eylem).")


def _render_benchmark_tab(
    scenarios: list[Scenario],
    planners: dict[str, PlannerFactory],
    is_real: dict[str, bool],
) -> None:
    """Render Tab 2: Multi-Scenario Benchmark & Performance Comparison Graphs."""
    st.subheader("Deneysel Benchmark Karşılaştırması")
    if not all(is_real.values()):
        st.error("Benchmark için üç üretim planlayıcısının da bulunması gerekir.")
        return

    b_c1, b_c2, b_c3 = st.columns([2, 1, 1])
    selected_names = b_c1.multiselect(
        "Benchmark Senaryoları",
        [s.name for s in scenarios],
        default=[s.name for s in scenarios],
    )
    num_seeds = b_c2.slider("Evrimsel Çalışma Sayısı (Tohumlar)", 1, 10, len(DEFAULT_SEEDS))
    max_gens = b_c3.slider("Maksimum Nesil (Benchmark)", 10, 200, 50, step=10)

    if st.button("Benchmark'ı Çalıştır", type="primary", disabled=not selected_names):
        chosen_scenarios = [s for s in scenarios if s.name in selected_names]
        seeds = [42 + i for i in range(num_seeds)]
        with st.spinner("Senaryolar ve tohumlar üzerinde benchmark çalıştırılıyor..."):
            report = run_benchmark(
                chosen_scenarios,
                planners,
                seeds=seeds,
                parameters={"max_generations": max_gens},
            )
        st.session_state.benchmark_report = report

    report = st.session_state.benchmark_report
    if report is None:
        st.info("BFS, Genetic Algorithm ve Hybrid GA'yı karşılaştırmak için **Benchmark'ı Çalıştır** düğmesine tıklayın.")
        return

    st.markdown("### Toplu Sonuçlar Tablosu")
    results_df = pd.DataFrame(report.to_rows()).rename(
        columns={
            "Scenario": "Senaryo",
            "Algorithm": "Algoritma",
            "Runs": "Çalışma Sayısı",
            "Goal Rate (%)": "Hedef Oranı (%)",
            "Valid Plan Rate (%)": "Geçerli Plan Oranı (%)",
            "Avg Plan Length": "Ortalama Plan Uzunluğu",
            "Best Plan Length": "En İyi Plan Uzunluğu",
            "Avg Time (ms)": "Ortalama Süre (ms)",
            "Avg Explored States": "Ortalama İncelenen Durum",
            "Avg Evaluated Chromosomes": "Ortalama Değerlendirilen Kromozom",
            "Avg Generations": "Ortalama Nesil",
            "Avg Invalid Actions": "Ortalama Geçersiz Eylem",
        }
    )
    results_df["Algoritma"] = results_df["Algoritma"].map(_algorithm_label)
    st.dataframe(results_df, hide_index=True, width="stretch")

    st.download_button(
        label="Benchmark Raporunu İndir (JSON)",
        data=report.to_json(),
        file_name="smart_blocks_benchmark.json",
        mime="application/json",
    )

    st.markdown("### Performans Grafikleri")
    g1, g2 = st.columns(2)
    with g1:
        st.pyplot(
            plot_metric_comparison(
                report.aggregates,
                metric_attr="goal_achievement_rate",
                ylabel="Hedefe Ulaşma Oranı (%)",
                title="Hedefe Ulaşma Oranı",
                scale=100.0,
            ),
            width="stretch",
        )
    with g2:
        st.pyplot(
            plot_metric_comparison(
                report.aggregates,
                metric_attr="avg_execution_time",
                ylabel="Ortalama Çalışma Süresi (ms)",
                title="Çalışma Süresi Karşılaştırması",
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
                ylabel="Ortalama Plan Uzunluğu (eylem)",
                title="Plan Uzunluğu Karşılaştırması (Başarılı Çalışmalar)",
            ),
            width="stretch",
        )
    with g4:
        st.pyplot(
            plot_metric_comparison(
                report.aggregates,
                metric_attr="valid_plan_rate",
                ylabel="Geçerli Plan Oranı (%)",
                title="Geçerli Plan Oranı",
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
                    curves, title=f"Nesiller Boyunca Ortalama Fitness — {sc_name}"
                ),
                width="stretch",
            )


def run_dashboard() -> None:
    """Entry point for the Smart Blocks Planner Streamlit application."""
    st.set_page_config(
        page_title="Smart Blocks Planner — Türkçe",
        layout="wide",
    )
    _init_session_state()

    st.title("Smart Blocks Planner")
    st.caption(
        "Blocks World üzerinde evrimsel otomatik planlama — "
        "Klasik BFS, Kısıtlamasız GA ve Hibrit Evrimsel-Sembolik GA karşılaştırması"
    )

    scenarios = get_default_scenarios()
    planners, is_real = get_available_planners()

    tab_interactive, tab_benchmark = st.tabs(
        ["Etkileşimli Planlayıcı ve 2B Görünüm", "Benchmark ve Karşılaştırmalar"]
    )
    with tab_interactive:
        _render_interactive_tab(scenarios, planners, is_real)
    with tab_benchmark:
        _render_benchmark_tab(scenarios, planners, is_real)
