# PLAN.md — Smart Blocks Planner

# Development Roadmap and Implementation Plan

**Project:** Smart Blocks Planner — Hybrid Evolutionary Planning Agent  
**Subject:** Evolutionary Automated Planning  
**Theoretical Foundation:** AIMA Chapters 4 and 11  
**Team Size:** 4 Members  
**Language:** Python 3.11+  
**Visualization:** Streamlit + Matplotlib

---

# 1. Project Goal

Develop an intelligent planning agent that solves the Blocks World problem by finding a sequence of actions that transforms an initial block arrangement into a target arrangement.

The project combines two approaches:

- **Evolutionary Planning:** Genetic Algorithm searches for effective action sequences.
- **Symbolic Planning:** A logical model defines legal actions, their preconditions and effects, and validates state transitions.

We will implement and compare three planning algorithms:

1. Classical BFS Planner.
2. Unconstrained Genetic Planner.
3. Hybrid Evolutionary-Symbolic Planner.

The final application will include an interactive 2D dashboard where users can configure block arrangements, run algorithms, observe the planning process and compare results.

## Main Research Question

Can combining a Genetic Algorithm with symbolic action validation produce better planning results than evolutionary search without symbolic constraints?

---

# 2. Project Scope

## 2.1. Features We Must Implement

| Feature | Priority | Current status |
|---|---|---|
| Blocks World environment | Required | Completed |
| State representation | Required | Completed |
| Four basic actions | Required | Completed |
| Preconditions and effects | Required | Completed |
| Legal action validation | Required | Completed |
| Classical BFS planner | Required | Pending |
| Unconstrained Genetic Algorithm | Required | Pending |
| Hybrid Genetic Algorithm | Required | Pending |
| Fitness evaluation | Required | Pending |
| 2D block visualization | Required | Pending |
| Interactive Streamlit dashboard | Required | Pending |
| Performance comparison | Required | Pending |
| Automated tests | Required | Environment tests completed; planner tests pending |

## 2.2. Features We Will Not Implement

To avoid unnecessary complexity, the initial version will not include:

- 3D graphics.
- Neural networks.
- Reinforcement Learning.
- External AI APIs.
- Multiple robots.
- Real-world robot simulation.
- Distributed computing.

The project focuses specifically on evolutionary and symbolic automated planning.

---

# 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| NumPy | Numerical operations |
| Matplotlib | 2D block rendering and graphs |
| Streamlit | Interactive web dashboard |
| Pytest | Unit and integration testing |
| Git and GitHub | Version control and collaboration |

## Installation

Create a virtual environment:

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

Install dependencies:

```bash
pip install numpy matplotlib streamlit pytest
```

Create `requirements.txt`:

```text
numpy
matplotlib
streamlit
pytest
```

Run the application:

```bash
streamlit run app.py
```

Run tests:

```bash
pytest
```

---

# 4. Environment Design

The environment represents a world containing blocks that can be moved and stacked.

Initially, we will support 3–5 blocks.

## 4.1. Block Representation

Each block has a unique identifier:

```python
blocks = ["A", "B", "C"]
```

A state will describe what supports each block.

Example:

```python
state = {
    "A": "TABLE",
    "B": "TABLE",
    "C": "TABLE"
}
```

This means all blocks are on the table.

Another example:

```python
state = {
    "A": "B",
    "B": "TABLE",
    "C": "TABLE"
}
```

This represents:

```text
    [A]       [C]
    [B]
-------------------
       TABLE
```

We will use two special values:

- `TABLE` — the block is on the table.
- `HAND` — the robot is currently holding the block.

The robot can hold only one block at a time.

The properties `CLEAR(block)` and `HAND_EMPTY` will be calculated from the current state instead of being stored separately.

## 4.2. State Validation

Every state must satisfy these rules:

1. Every block has exactly one support.
2. A block cannot support itself.
3. A block cannot support multiple blocks.
4. There cannot be circular stacking relationships.
5. At most one block can be held.
6. A held block cannot support another block.

These rules prevent impossible environment configurations.

## 4.3. Initial State and Goal State

Users must be able to define:

- Initial arrangement.
- Target arrangement.

Example:

Initial:

```text
    [A]       [B]       [C]
-----------------------------
            TABLE
```

Goal:

```text
             [A]
             [B]
             [C]
-----------------------------
            TABLE
```

The planner must find a valid sequence of actions that reaches the target arrangement.

For the initial implementation, we will use complete target configurations, where every block's intended support is defined.

---

# 5. Symbolic Action Model

The symbolic model is responsible for determining which actions are legal.

We will implement four actions.

## 5.1. PICKUP(A)

Pick up a block from the table.

Preconditions:

- A is on the table.
- A is clear.
- Robot's hand is empty.

Effects:

- A is moved from TABLE to HAND.

## 5.2. PUTDOWN(A)

Put a held block on the table.

Preconditions:

- Robot is holding A.

Effects:

- A is moved from HAND to TABLE.

## 5.3. STACK(A, B)

Place block A on top of block B.

Preconditions:

- Robot is holding A.
- B is clear.
- A and B are different.

Effects:

- A is moved onto B.
- Robot's hand becomes empty.

## 5.4. UNSTACK(A, B)

Remove block A from block B.

Preconditions:

- A is on B.
- A is clear.
- Robot's hand is empty.

Effects:

- A is moved to HAND.
- B becomes clear.

## 5.5. Implementation Requirements

File: `environment/actions.py`

Implement:

```python
class Action:
    name: str
    block: str
    target: str | None
```

Actions must support:

```python
is_legal(state, action) -> bool
```

```python
apply_action(state, action) -> State
```

An illegal action must not modify the original state.

`apply_action` should reject illegal actions, for example by raising an `InvalidActionError`.

Legal action generation must return all actions that can currently be executed.

```python
get_legal_actions(state) -> list[Action]
```

Actions must have a deterministic ordering to ensure reproducible results.

---

# 6. Planning Algorithms

The project contains three independent planners that use the same environment.

All planners must return results using a shared interface.

```python
class PlanningResult:
    success: bool
    plan: list
    execution_time: float
    explored_states: int
    fitness_history: list
```

The exact implementation can use Python dataclasses.

All planners must implement:

```python
solve(initial_state, goal_state) -> PlanningResult
```

---

# 7. Planner 1 — Classical BFS

File: `planners/bfs_planner.py`

## Objective

Implement a classical state-space search algorithm.

BFS explores possible states level by level until it finds the target arrangement.

## Implementation Steps

**Step 1.** Create a queue containing the initial state.

**Step 2.** Create a visited set to prevent repeated exploration.

**Step 3.** Remove the next state from the queue.

**Step 4.** Check whether the current state matches the goal.

**Step 5.** Generate all legal actions.

**Step 6.** Apply each action to create new states.

**Step 7.** Add previously unexplored states to the queue.

**Step 8.** Continue until the goal is found or no states remain.

## Important Requirements

- Store parent states to reconstruct the final plan.
- Use a unique state key for the visited set.
- Count expanded states.
- Measure execution time.
- Return failure when no solution exists within the configured search limit.

BFS will serve as the classical baseline.

Since all actions have equal cost, BFS finds a shortest valid plan when it finds a solution.

---

# 8. Planner 2 — Unconstrained Genetic Algorithm

File: `planners/genetic_planner.py`

## Objective

Use evolutionary search to find a sequence of actions without filtering illegal actions during chromosome execution.

This planner will demonstrate the limitations of an evolutionary algorithm without legality-aware action selection.

## 8.1. Chromosome Representation

A chromosome is a sequence of action IDs.

Example:

```text
[2, 0, 5, 3, 1, 4]
```

Each integer corresponds to an action from a predefined action library.

For three blocks, the library contains possible combinations of:

- PICKUP(A)
- PUTDOWN(A)
- STACK(A, B)
- UNSTACK(A, B)

Combinations that violate basic action structure, such as STACK(A, A), are excluded from the library.

However, an action may still be illegal in a particular state.

## 8.2. Population Initialization

Generate a population of random chromosomes.

Initial parameters:

| Parameter | Value |
|---|---:|
| Population size | 100 |
| Maximum generations | 200 |
| Chromosome length | 20 |
| Mutation rate | 0.10 |
| Crossover rate | 0.80 |
| Elitism | 2 |
| Selection | Tournament Selection |

These are starting parameters, not guaranteed optimal values.

## 8.3. Chromosome Evaluation

For every chromosome:

1. Copy the initial state.
2. Read actions in sequence.
3. Check whether each action is legal.
4. Execute legal actions.
5. Count illegal actions.
6. Calculate progress toward the goal.
7. Stop execution if the goal is reached.

An illegal action:

- Increases the invalid-action counter.
- Does not change the current state.
- Does not stop chromosome evaluation.

## 8.4. Genetic Operations

Implement:

- Random population generation.
- Fitness evaluation.
- Tournament selection.
- Single-point crossover.
- Random mutation.
- Elitism.

## 8.5. Stopping Conditions

Stop evolution when:

- A valid solution is found.
- Maximum generations are reached.
- An optional execution-time limit is reached.

Save the best fitness score from every generation.

---

# 9. Planner 3 — Hybrid Evolutionary-Symbolic Planner

File: `planners/hybrid_planner.py`

## Objective

Implement the main project contribution by combining the Genetic Algorithm with symbolic action validation.

Unlike the unconstrained planner, the hybrid planner must never execute an illegal action.

## 9.1. Chromosome Representation

Each chromosome contains integer genes representing action preferences.

Example:

```text
[2, 0, 3, 1, 2, 0]
```

The genes do not represent specific actions directly.

Instead, they select an action from the currently available legal actions.

## 9.2. Decoding Process

For every gene:

1. Get the current state.
2. Ask the symbolic model for all legal actions.
3. Sort legal actions using a deterministic order.
4. Read the current gene.
5. Select an action using its index:

```python
action_index = gene % len(legal_actions)
```

6. Execute the selected action.
7. Update the state.
8. Continue with the next gene.

If the target state is reached, stop the chromosome evaluation.

This representation ensures that every executed action is legal.

## 9.3. Genetic Operations

The hybrid planner uses the same evolutionary operations as the unconstrained planner:

- Population initialization.
- Tournament selection.
- Crossover.
- Mutation.
- Elitism.

The difference is how chromosomes are decoded and evaluated.

## 9.4. Expected Advantage

The hybrid planner uses symbolic knowledge to avoid wasting actions on impossible operations.

However, legal actions do not necessarily lead to the goal.

The genetic algorithm still needs to discover a useful sequence of actions.

The hybrid planner does not guarantee an optimal solution.

---

# 10. Fitness Function

File: `evolution/fitness.py`

The fitness function measures the quality of a candidate plan.

We will use:

```text
Fitness =
    1000 * GoalReached
    + 20 * GoalProgress
    - 2 * PlanLength
    - 5 * InvalidActions
```

Where:

- `GoalReached` is 1 if the target state is achieved; otherwise 0.
- `GoalProgress` is the number of target block relationships currently satisfied.
- `PlanLength` is the number of executed actions.
- `InvalidActions` is the number of illegal actions.

For the hybrid planner, `InvalidActions` is always zero.

The fitness function should be shared between both evolutionary planners.

The coefficients can be adjusted after preliminary experiments.

A solution must always receive a higher score than a non-solution, even if the non-solution has better partial goal progress.

---

# 11. Genetic Algorithm Module Structure

The evolutionary components will be separated into individual files.

```text
evolution/
    chromosome.py
    population.py
    fitness.py
    selection.py
    crossover.py
    mutation.py
```

## Responsibilities

**chromosome.py**

- Store genes.
- Create random chromosomes.
- Copy chromosomes.

**population.py**

- Initialize populations.
- Store chromosomes.
- Sort candidates by fitness.

**fitness.py**

- Simulate candidate plans.
- Evaluate goal achievement.
- Calculate fitness scores.

**selection.py**

- Implement tournament selection.

**crossover.py**

- Implement single-point crossover.

**mutation.py**

- Randomly modify genes.

Both evolutionary planners should reuse these components wherever possible.

---

# 12. 2D Visualization and Dashboard

File: `visualization/dashboard.py`

Entry point: `app.py`

## Objective

Build a visual interface where users can configure problems and observe how different planners work.

We will use Streamlit and Matplotlib.

No 3D rendering is required.

## 12.1. Dashboard Layout

The dashboard will contain five areas.

### Area 1 — Problem Configuration

Allow users to:

- Select the number of blocks.
- Choose or configure the initial arrangement.
- Choose or configure the target arrangement.
- Select a planning algorithm.

Available algorithms:

- BFS
- Genetic Algorithm
- Hybrid Genetic Algorithm

### Area 2 — Block Visualization

Display three arrangements:

- Initial State.
- Goal State.
- Current State.

Blocks must be drawn as colored rectangles with their identifiers.

Example:

```text
       INITIAL STATE

       [A]       [C]
       [B]
-----------------------
         TABLE
```

### Area 3 — Evolution Information

Display:

- Current generation.
- Best fitness score.
- Population size.
- Number of successful candidates.
- Number of invalid actions.

### Area 4 — Performance Graphs

Implement:

- Fitness improvement over generations.
- Planning time comparison.
- Plan length comparison.
- Goal achievement rate.

### Area 5 — Plan Execution

Display:

- Generated action sequence.
- Current action.
- Execution progress.
- Planning result.

Provide buttons:

- Start Planning.
- Next Step.
- Reset.
- Run Again.

## 12.2. Step-by-Step Visualization

The planner should return a complete action sequence.

The dashboard will execute this sequence one action at a time when the user presses Next Step.

After each action:

1. Update the current state.
2. Redraw the blocks.
3. Highlight the executed action.
4. Update the progress indicator.

This approach avoids unnecessary animation complexity.

## 12.3. Visual Design

Use a simple, clean dashboard.

Suggested layout:

```text
+-------------------------------------------------------+
|                  SMART BLOCKS PLANNER                 |
+-------------------------------------------------------+
| Algorithm: [Hybrid GA]    Blocks: [3]                 |
|                                                       |
| [START PLANNING]                                      |
+-------------------------------------------------------+
|                                                       |
| INITIAL STATE     GOAL STATE       CURRENT STATE       |
|                                                       |
|   [A]               [A]              [A]              |
|   [B]               [B]              [C]              |
|   [C]               [C]              [B]              |
| ----------------   -------------   -------------      |
|                                                       |
+-------------------------------------------------------+
|                   EVOLUTION PROCESS                   |
|                                                       |
| Generation: 45              Best Fitness: 980         |
|                                                       |
|            [Fitness Progress Graph]                    |
|                                                       |
+-------------------------------------------------------+
| Action: STACK(A, B)       [NEXT STEP] [RESET]          |
+-------------------------------------------------------+
```

The diagram is an example of the planned interface, not a fixed implementation requirement.

---

# 13. Experimental Evaluation

File: `experiments/benchmark.py`

File: `experiments/metrics.py`

## Objective

Compare all three planners using the same test problems.

## 13.1. Test Scenarios

Prepare at least three scenarios.

| Scenario | Number of Blocks | Difficulty |
|---|---:|---|
| Scenario 1 | 3 | Easy |
| Scenario 2 | 4 | Medium |
| Scenario 3 | 5 | Hard |

Each scenario must have:

- A valid initial state.
- A valid target state.
- A known reachable solution.

Use BFS to verify that every benchmark scenario is solvable before running evolutionary experiments.

## 13.2. Evaluation Metrics

### Valid Plan Rate

Percentage of candidate plans that contain only legal actions.

### Goal Achievement Rate

Percentage of independent runs that reach the target state.

### Plan Length

Number of actions in a successful plan.

### Execution Time

Time required to produce a solution or finish the search.

### Search Effort

For BFS, record expanded states.

For GA and Hybrid GA, record evaluated chromosomes and generations.

These quantities should be reported separately because they measure different types of search effort.

### Fitness Improvement

Track the best fitness value over successive generations.

## 13.3. Experimental Procedure

1. Prepare the test scenarios.
2. Run BFS on every scenario.
3. Run the unconstrained GA multiple times.
4. Run the hybrid GA multiple times.
5. Use different random seeds for evolutionary runs.
6. Collect all measurements.
7. Calculate average values and success rates.
8. Generate comparison tables and graphs.

Use at least five independent runs per scenario for the evolutionary algorithms.

Do not remove failed runs from the success-rate calculation.

For timing comparisons, measure the planning algorithms separately from dashboard rendering.

## 13.4. Expected Results

We expect:

- BFS to find shortest plans for the tested scenarios.
- Unconstrained GA to generate some illegal actions.
- Hybrid GA to generate only legal action sequences.
- Hybrid GA to potentially improve search efficiency compared with unconstrained GA.

These are hypotheses, not guaranteed experimental outcomes.

The final report must include actual measurements, including cases where GA or Hybrid GA performs worse than BFS.

---

# 14. Testing Strategy

All components must be tested independently before integration.

## 14.1. Environment Tests

Test cases:

- Creating a valid state.
- Rejecting invalid states.
- Detecting clear blocks.
- Detecting held blocks.
- Detecting circular arrangements.

## 14.2. Action Tests

Test:

- PICKUP from TABLE.
- PUTDOWN while holding a block.
- STACK onto a clear block.
- UNSTACK a clear block.
- Reject PICKUP when the robot's hand is occupied.
- Reject STACK when the target block is not clear.

## 14.3. Planner Tests

Test:

- BFS finds a solution.
- BFS returns an optimal plan for a small scenario.
- GA returns a valid result structure.
- Hybrid GA never executes illegal actions.
- All successful plans reach the target state.

## 14.4. Dashboard Tests

Check:

- User can select an algorithm.
- Initial and goal states are displayed correctly.
- Planner results are shown correctly.
- Step-by-step execution updates the visualization.

---

# 15. Final Project Structure

The final repository should have this structure:

```text
SmartBlocksPlanner/
│
├── environment/
│   ├── __init__.py
│   ├── state.py
│   ├── actions.py
│   └── simulator.py
│
├── planners/
│   ├── __init__.py
│   ├── bfs_planner.py
│   ├── genetic_planner.py
│   └── hybrid_planner.py
│
├── evolution/
│   ├── __init__.py
│   ├── chromosome.py
│   ├── population.py
│   ├── fitness.py
│   ├── selection.py
│   ├── crossover.py
│   └── mutation.py
│
├── experiments/
│   ├── __init__.py
│   ├── benchmark.py
│   └── metrics.py
│
├── visualization/
│   ├── __init__.py
│   └── dashboard.py
│
├── tests/
│   ├── test_state.py
│   ├── test_actions.py
│   ├── test_bfs.py
│   ├── test_genetic.py
│   └── test_hybrid.py
│
├── app.py
├── requirements.txt
├── README.md
└── PLAN.md
```

---

# 16. Team Responsibilities

The project will be divided between four members.

## Member 1 — Yerassyl khan Akhmetov — Environment and Symbolic Model

**Files:**

```text
environment/
    state.py
    actions.py
    simulator.py

tests/
    test_state.py
    test_actions.py
```

Tasks:

1. Implement block state representation.
2. Implement state validation.
3. Implement clear-block detection.
4. Implement hand-empty detection.
5. Implement four basic actions.
6. Implement action preconditions and effects.
7. Implement legal action generation.
8. Implement goal checking.
9. Write unit tests.

**Final deliverable:** A working Blocks World environment with a complete symbolic action model.

## Member 2 — Raniya Ömeroğlu — Genetic Algorithm

**Files:**

```text
evolution/
    chromosome.py
    population.py
    fitness.py
    selection.py
    crossover.py
    mutation.py

planners/
    genetic_planner.py

tests/
    test_genetic.py
```

Tasks:

1. Implement chromosome representation.
2. Generate random populations.
3. Implement chromosome evaluation.
4. Implement fitness function.
5. Implement tournament selection.
6. Implement crossover.
7. Implement mutation.
8. Implement elitism.
9. Implement the unconstrained Genetic Planner.
10. Track fitness over generations.

**Final deliverable:** A working unconstrained evolutionary planner.

## Member 3 — Hamza Bayır — BFS and Hybrid Planner

**Files:**

```text
planners/
    bfs_planner.py
    hybrid_planner.py

tests/
    test_bfs.py
    test_hybrid.py
```

Tasks:

1. Implement BFS.
2. Implement state-space exploration.
3. Implement parent-state tracking.
4. Reconstruct BFS solutions.
5. Integrate the symbolic model with evolutionary planning.
6. Implement chromosome decoding using legal action preferences.
7. Ensure Hybrid GA generates only legal actions.
8. Compare all three planners.
9. Test planning results.

**Final deliverable:** A working classical planner and hybrid evolutionary-symbolic planner.

## Member 4 — Ömer Kaya — Dashboard and Experiments

**Files:**

```text
visualization/
    dashboard.py

experiments/
    benchmark.py
    metrics.py

app.py
```

Tasks:

1. Create Streamlit application.
2. Implement input controls.
3. Implement 2D block rendering.
4. Display initial, goal and current states.
5. Implement step-by-step execution.
6. Display algorithm information.
7. Plot fitness progress.
8. Implement benchmark execution.
9. Collect experimental results.
10. Generate comparison graphs and tables.

**Final deliverable:** An interactive dashboard and experimental evaluation.

---

# 17. Development Phases

Development must follow the order below to minimize integration problems.

## Phase 1 — Project Setup

**Goal:** Prepare the repository and define common interfaces.

Tasks:

1. Create a GitHub repository.
2. Create the project directory structure.
3. Add requirements.txt.
4. Create a virtual environment.
5. Define shared State and Action interfaces.
6. Agree on the format of PlanningResult.
7. Create basic tests.

**Completion criteria:**

All four members can run the project and understand the shared interfaces.

## Phase 2 — Environment Implementation

**Goal:** Create the Blocks World environment.

Tasks:

1. Implement State.
2. Implement state validation.
3. Implement block relationships.
4. Implement legal action checks.
5. Implement action execution.
6. Implement goal checking.
7. Test all action transitions.

**Completion criteria:**

The environment can execute a manually defined valid plan and reject illegal actions.

Example:

```text
Initial:
A on TABLE
B on TABLE

Actions:
PICKUP(A)
STACK(A, B)

Result:
A on B
B on TABLE
```

## Phase 3 — Classical BFS

**Goal:** Implement the baseline planner.

Tasks:

1. Implement a state queue.
2. Implement visited-state tracking.
3. Generate legal successors.
4. Implement goal detection.
5. Reconstruct the plan.
6. Measure execution time and expanded states.

**Completion criteria:**

BFS can solve small Blocks World scenarios and return valid shortest plans.

## Phase 4 — Genetic Algorithm

**Goal:** Implement unconstrained evolutionary planning.

Tasks:

1. Implement chromosomes.
2. Generate random populations.
3. Simulate action sequences.
4. Calculate fitness.
5. Implement tournament selection.
6. Implement crossover.
7. Implement mutation.
8. Implement elitism.
9. Track fitness across generations.

**Completion criteria:**

The GA runs for multiple generations, evaluates candidates and returns its best plan.

## Phase 5 — Hybrid Planner

**Goal:** Combine evolution with symbolic action validation.

Tasks:

1. Reuse GA components.
2. Implement legal action generation.
3. Implement chromosome decoding.
4. Execute only legal actions.
5. Evaluate resulting plans.
6. Track the best solution.
7. Test different scenarios.

**Completion criteria:**

Hybrid GA produces action sequences that contain no illegal executed actions.

## Phase 6 — Dashboard Development

**Goal:** Make the project visually understandable.

Tasks:

1. Create the Streamlit application.
2. Create the problem configuration interface.
3. Draw initial and target states.
4. Draw current state.
5. Add algorithm selection.
6. Connect the planners.
7. Display the resulting plan.
8. Add step-by-step execution.
9. Display fitness and performance graphs.

**Completion criteria:**

A user can configure a problem, run a planner and observe its solution.

## Phase 7 — Experiments and Benchmarking

**Goal:** Collect evidence for the project comparison.

Tasks:

1. Prepare three test scenarios.
2. Verify that each scenario is solvable.
3. Run BFS.
4. Run GA multiple times.
5. Run Hybrid GA multiple times.
6. Measure execution times.
7. Measure success rates.
8. Compare plan lengths.
9. Generate graphs and tables.

**Completion criteria:**

The team has reproducible experimental results for all three algorithms.

## Phase 8 — Final Integration and Presentation

Tasks:

1. Integrate all modules.
2. Run the complete test suite.
3. Fix integration bugs.
4. Prepare demonstration scenarios.
5. Prepare comparison charts.
6. Update README.md.
7. Prepare the project presentation.
8. Document limitations and conclusions.

**Completion criteria:**

The complete application runs successfully and demonstrates all three planners.

---

# 18. Suggested Timeline

Estimated timeline: 15 working days.

| Days | Phase | Main Responsibility |
|---|---|---|
| 1 | Project setup and interfaces | All members |
| 2–3 | Environment and symbolic model | Member 1 — Yerassyl khan Akhmetov |
| 4–5 | BFS | Member 3 — Hamza Bayır |
| 4–7 | Genetic Algorithm | Member 2 — Raniya Ömeroğlu |
| 8–9 | Hybrid Planner | Member 3 — Hamza Bayır |
| 8–10 | Dashboard | Member 4 — Ömer Kaya |
| 11–12 | Integration | All members |
| 13–14 | Experiments and testing | All members |
| 15 | Documentation and presentation | All members |

Some tasks can run in parallel after the shared interfaces are agreed upon.

---

# 19. Git Collaboration Rules

To avoid conflicts, every member should work on a separate branch.

Suggested branches:

```text
main
feature/environment
feature/genetic-algorithm
feature/planners
feature/dashboard
```

Workflow:

1. Pull the latest changes from main.
2. Work only on the assigned branch.
3. Commit changes regularly.
4. Push the branch.
5. Create a Pull Request.
6. Test the integrated changes.
7. Merge into main.

Suggested commit naming:

```text
feat(environment): implement block state
feat(environment): add action validation
feat(planner): implement BFS
feat(ga): add chromosome representation
feat(ga): implement mutation
feat(hybrid): add legal action decoding
feat(ui): add 2D block visualization
test(environment): add action transition tests
```

Shared interfaces must not be changed independently without informing the other members.

---

# 20. Definition of Done

The project is considered complete when all the following conditions are satisfied.

### Environment

- [ ] Blocks can be represented correctly.
- [ ] All four actions work.
- [ ] Illegal actions are rejected.
- [ ] Goal checking works.

### Planning

- [ ] BFS finds valid shortest plans for tested small instances.
- [ ] Unconstrained GA evaluates candidate plans.
- [ ] Hybrid GA uses symbolic action validation.
- [ ] All successful plans reach the target state.

### Evolution

- [ ] Population initialization works.
- [ ] Selection works.
- [ ] Crossover works.
- [ ] Mutation works.
- [ ] Fitness history is recorded.

### Dashboard

- [ ] User can configure the problem.
- [ ] User can select an algorithm.
- [ ] Initial and target states are visible.
- [ ] Current state updates after each action.
- [ ] Fitness and performance graphs are visible.

### Experiments

- [ ] Three scenarios have been tested.
- [ ] Evolutionary planners have been run with multiple random seeds.
- [ ] Success rates are calculated.
- [ ] Execution times are recorded.
- [ ] Plan lengths are compared.
- [ ] Actual results are included in the final report.

---

# 21. Final Demonstration Scenario

The final presentation should follow this sequence.

**Step 1 — Introduce the Problem**

Show the initial and target block arrangements.

**Step 2 — Run BFS**

Demonstrate how classical search finds a shortest plan.

**Step 3 — Run Genetic Algorithm**

Show the evolutionary process and demonstrate how invalid actions can affect search.

**Step 4 — Run Hybrid GA**

Show how symbolic validation restricts the agent to legal actions.

**Step 5 — Show Evolution**

Display how the best fitness changes across generations.

**Step 6 — Compare Algorithms**

Present actual measurements of:

- Success rate.
- Planning time.
- Plan length.
- Search effort.
- Valid plan rate.

**Step 7 — Explain the Conclusion**

Discuss the strengths and limitations of each approach.

---

# 22. Expected Final Deliverables

At the end of development, the team must provide:

1. GitHub repository with complete source code.
2. Working Blocks World environment.
3. Three planning algorithms.
4. Interactive Streamlit dashboard.
5. 2D block visualization.
6. Unit and integration tests.
7. Experimental results and graphs.
8. README.md with installation and execution instructions.
9. Final project report.
10. Presentation demonstrating the system.

## Final Research Objective

The project aims to demonstrate how evolutionary algorithms can be integrated with symbolic knowledge to solve automated planning problems.

BFS provides a classical baseline, the unconstrained Genetic Algorithm demonstrates evolutionary search without action filtering, and the Hybrid Planner demonstrates how symbolic constraints can guide evolutionary planning.

The final evaluation will determine the practical advantages and limitations of each approach.
---
# 23. Stage 6 Integration Handoff

The shared environment contract has been prepared for team integration in [docs/CONTRACT.en.md](CONTRACT.en.md). It contains the current and planned file list, canonical State and Action construction examples, a complete plan execution example, strict and evaluation-mode simulator usage, the shared planner result contract, exception behavior, verification commands, and an integration checklist.

The environment implementation is ready for BFS, unconstrained GA, Hybrid GA, experiments, and dashboard work to use without duplicating state or action semantics.

---

# 24. Current Implementation Status

The repository currently contains the completed Blocks World environment and its automated tests. The implemented files are `environment/state.py`, `environment/actions.py`, `environment/simulator.py`, `environment/__init__.py`, `tests/test_state.py`, `tests/test_actions.py`, and `tests/test_simulator.py`.

The completed environment supports validated `State` objects, `TABLE` and `HAND` supports, state copying and stable keys, complete goal comparison, clear-block and hand queries, the `PICKUP`, `PUTDOWN`, `STACK`, and `UNSTACK` actions, atomic transitions, deterministic legal-action generation, and strict or evaluation-mode plan simulation.

The BFS planner, unconstrained GA, Hybrid GA, shared planning-result implementation, experiments, visualization, Streamlit application, and their integration tests are not present yet. They remain the next implementation tasks and must use the shared environment contract instead of duplicating state or action rules.
