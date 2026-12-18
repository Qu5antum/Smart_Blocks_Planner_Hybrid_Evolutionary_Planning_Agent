member

# Smart Blocks Planner
## Hybrid Evolutionary Planning Agent

### 1. Project Overview

**Project title:** Smart Blocks Planner: Hybrid Evolutionary Planning Agent

**Subject:** Artificial Intelligence — Evolutionary Automated Planning

**Theoretical background:** AIMA, Chapters 4 and 11

**Programming language:** Python

**Team size:** 4 members

### 1.1. Problem Definition

The Blocks World problem is a classical artificial intelligence planning problem.

The environment consists of several blocks placed on a table or stacked on top of each other. An agent must transform the initial arrangement into a target arrangement by executing a sequence of actions.

However, not every action is possible at every moment. For example, an agent cannot move a block if another block is placed on top of it.

Our objective is to develop a hybrid planning agent that combines:

- Genetic Algorithm (GA) for searching and improving action sequences.
- Symbolic Planning for representing states, actions, preconditions and effects.
- Classical BFS (Breadth-First Search) as a baseline planning algorithm.

The system will compare these approaches and evaluate their performance.

### 1.2. Main Research Question

Can a hybrid evolutionary-symbolic planning agent find valid plans efficiently, and how does its performance compare with classical BFS and an unconstrained evolutionary planner?

---

# 2. Environment: Blocks World

### 2.1. Environment Description

The environment contains a set of blocks identified by letters:

A, B, C, D, E.

Each block can be:
- On the table.
- On top of another block.
- Clear (no block on top of it).

Only clear blocks can be moved.

We will initially use three blocks and gradually increase the difficulty to five blocks.

### 2.2. Example Problem

**Initial State:**

    [A]       [B]       [C]
    -----------------------
             TABLE

**Goal State:**

             [A]
             [B]
             [C]
    -----------------------
             TABLE

The agent must discover a sequence of actions that transforms the initial state into the goal state.

### 2.3. State Representation

We will represent the environment using symbolic predicates.

Example:

    ON(A, TABLE)
    ON(B, TABLE)
    ON(C, TABLE)
    CLEAR(A)
    CLEAR(B)
    CLEAR(C)
    HAND_EMPTY

The state will be stored as a Python data structure.

Example:

    {
        "A": "TABLE",
        "B": "TABLE",
        "C": "TABLE"
    }

Here, the value represents the block or table supporting each block.

---

# 3. Symbolic Planning Model

This component defines what the agent can and cannot do.

### 3.1. Available Actions

We will implement four basic actions.

| Action | Description |
|---|---|
| PICKUP(A) | Pick up block A from the table |
| PUTDOWN(A) | Put block A on the table |
| STACK(A,B) | Place A on top of B |
| UNSTACK(A,B) | Remove A from B |

### 3.2. Preconditions and Effects

Each action has preconditions that must be satisfied before execution.

**PICKUP(A)**

Preconditions:
- A is on the table.
- A is clear.
- The robot's hand is empty.

Effects:
- Remove ON(A, TABLE).
- Remove CLEAR(A).
- Add HOLDING(A).

**PUTDOWN(A)**

Preconditions:
- The robot is holding A.

Effects:
- Add ON(A, TABLE).
- Add CLEAR(A).
- Remove HOLDING(A).

**STACK(A,B)**

Preconditions:
- The robot is holding A.
- B is clear.
- A and B are different blocks.

Effects:
- Add ON(A,B).
- Add CLEAR(A).
- Remove CLEAR(B).
- Remove HOLDING(A).

**UNSTACK(A,B)**

Preconditions:
- A is on B.
- A is clear.
- The robot's hand is empty.

Effects:
- Remove ON(A,B).
- Remove CLEAR(A).
- Add CLEAR(B).
- Add HOLDING(A).

The symbolic model will validate every action and update the environment after successful execution.

---

# 4. Three Planning Approaches

The main experimental part of our project will compare three approaches.

### 4.1. Approach 1: Classical BFS Planner

BFS explores possible states until it finds a state satisfying the goal.

Process:

1. Start from the initial state.
2. Generate all legal actions.
3. Apply each action to generate new states.
4. Explore states level by level.
5. Stop when the goal is reached.

BFS will serve as our classical baseline.

Advantages:
- Finds an optimal plan when all actions have equal cost.
- Guarantees a solution if one exists in a finite reachable state space.

Disadvantages:
- Can explore many states.
- Becomes expensive as the number of blocks increases.

### 4.2. Approach 2: Unconstrained Evolutionary Planner

This approach uses a Genetic Algorithm to generate action sequences.

Each chromosome represents a potential plan.

Example:

    Chromosome:
    PICKUP(A)
    STACK(A,B)
    UNSTACK(C,B)
    PUTDOWN(C)

The algorithm operates as follows:

1. Generate a population of random action sequences.
2. Simulate each sequence.
3. Calculate its fitness.
4. Select the best chromosomes.
5. Apply crossover and mutation.
6. Create a new generation.
7. Repeat until a solution is found or the generation limit is reached.

Invalid actions are penalized, and the symbolic simulator does not apply their effects.

This approach demonstrates what happens when evolution searches without legality-aware planning.

### 4.3. Approach 3: Hybrid Evolutionary-Symbolic Planner

This is our main proposed approach.

It combines genetic search with symbolic action validation.

Unlike the unconstrained planner, the hybrid planner generates only legal actions during plan decoding.

Each chromosome contains integer genes representing action preferences.

For example:

    Chromosome:
    [2, 0, 3, 1, 2, 0]

At each step:

1. The symbolic model determines which actions are currently legal.
2. Legal actions are placed in a deterministic order.
3. The current gene selects one of those actions.
4. The action is executed.
5. The environment is updated.
6. The next gene is interpreted using the new state.

This means the same gene can represent different actions in different states.

Crossover and mutation modify the genes, allowing the algorithm to explore different valid action sequences.

The planner evaluates the resulting plans and evolves better chromosomes.

**Important:** The hybrid planner guarantees that decoded actions are legal, but it does not guarantee that every generated plan reaches the goal or that its solution is optimal.

---

# 5. Genetic Algorithm Design

### 5.1. Chromosome Representation

A chromosome represents a sequence of action preferences.

Example:

    [1, 3, 0, 2, 1, 0]

Initial configuration:

| Parameter | Value |
|---|---:|
| Population size | 100 |
| Maximum generations | 200 |
| Chromosome length | 20 |
| Mutation rate | 10% |
| Crossover rate | 80% |
| Selection method | Tournament Selection |
| Elitism | Top 2 chromosomes |

These are initial experimental parameters and can be adjusted after testing.

### 5.2. Selection

Tournament Selection chooses several chromosomes randomly and selects the one with the highest fitness.

Better plans have a higher chance of being selected.

### 5.3. Crossover

Two parent chromosomes exchange parts of their sequences.

Example:

    Parent 1: [1, 2, 3, 4, 5, 6]
    Parent 2: [6, 5, 4, 3, 2, 1]

    Child 1:  [1, 2, 3, 3, 2, 1]
    Child 2:  [6, 5, 4, 4, 5, 6]

### 5.4. Mutation

Mutation randomly changes one or more genes.

Example:

    Before: [1, 2, 3, 4, 5, 6]
    After:  [1, 2, 0, 4, 5, 6]

Mutation helps maintain population diversity and avoid premature convergence.

### 5.5. Fitness Function

The fitness function evaluates the quality of each candidate plan.

We propose:

    Fitness =
        1000 × GoalReached
        + 10 × GoalProgress
        - 2 × PlanLength
        - 5 × InvalidActions

Where:

- GoalReached = 1 if the goal is reached, otherwise 0.
- GoalProgress = number of goal relations achieved.
- PlanLength = number of executed actions.
- InvalidActions = number of invalid actions.

For the hybrid planner, invalid actions should always be zero because illegal actions are excluded during decoding.

The fitness function rewards reaching the goal, encourages progress and penalizes unnecessarily long plans.

The coefficients will be tuned through preliminary experiments.

---

# 6. Handling Invalid Actions

One of the most important challenges is handling actions that cannot be executed.

For example:

    Initial State:
    A on B
    B on TABLE

    Action:
    PICKUP(B)

This action is invalid because B is not clear.

Our system handles this differently depending on the planning approach.

| Planner | Invalid action handling |
|---|---|
| BFS | Never generates illegal actions |
| Unconstrained GA | Penalizes invalid actions |
| Hybrid GA | Generates only legal actions |

This comparison demonstrates the importance of combining evolutionary search with symbolic knowledge.

---

# 7. System Architecture

The project will consist of the following modules:

    SmartBlocksPlanner/
    │
    ├── environment/
    │   ├── state.py
    │   ├── actions.py
    │   └── simulator.py
    │
    ├── planners/
    │   ├── bfs_planner.py
    │   ├── genetic_planner.py
    │   └── hybrid_planner.py
    │
    ├── evolution/
    │   ├── chromosome.py
    │   ├── population.py
    │   ├── selection.py
    │   ├── crossover.py
    │   ├── mutation.py
    │   └── fitness.py
    │
    ├── experiments/
    │   ├── benchmark.py
    │   └── metrics.py
    │
    ├── visualization/
    │   └── dashboard.py
    │
    ├── tests/
    │
    └── main.py

### Module Responsibilities

**Environment:** Represents blocks, states and legal actions.

**Planners:** Implements BFS, unconstrained GA and hybrid GA.

**Evolution:** Contains genetic algorithm operations.

**Experiments:** Runs test scenarios and calculates metrics.

**Visualization:** Displays block arrangements, action sequences and performance graphs.

---

# 8. User Interface and Visualization

We want the project to be understandable without examining the source code.

We will implement a simple interactive dashboard using Streamlit.

### 8.1. Main Dashboard

The interface will contain:

**1. Environment Configuration**

- Select the number of blocks.
- Define the initial state.
- Define the target state.
- Select the planning algorithm.

**2. Planning Process**

Display:
- Current generation.
- Best fitness score.
- Current best chromosome.
- Number of successful plans.
- Planning status.

**3. Block Visualization**

Show the initial arrangement, target arrangement and resulting arrangement.

Allow the user to execute the resulting plan step by step.

**4. Performance Graphs**

Display:
- Fitness improvement across generations.
- Execution time comparison.
- Number of explored states.
- Solution length.
- Goal achievement rate.

The dashboard will make the evolutionary process visible rather than presenting only the final result.

---

# 9. Experimental Evaluation

The goal is not only to build an agent but also to evaluate whether evolutionary planning provides practical benefits.

### 9.1. Algorithms to Compare

| Algorithm | Description |
|---|---|
| BFS | Classical state-space planning |
| GA | Evolutionary planning without legality-aware decoding |
| Hybrid GA | Evolutionary planning with symbolic action validation |

All algorithms will use the same initial states, goals and action definitions.

### 9.2. Test Scenarios

We will prepare several scenarios with increasing difficulty.

| Scenario | Blocks | Description |
|---|---:|---|
| Easy | 3 | Simple rearrangement |
| Medium | 4 | Multiple block movements |
| Hard | 5 | More complex stacking arrangements |

Each scenario will have a predefined initial state and goal state.

### 9.3. Evaluation Metrics

**1. Valid Plan Rate**

Percentage of generated plans that contain no illegal actions.

**2. Goal Achievement Rate**

Percentage of runs that successfully reach the goal.

**3. Plan Length**

Number of actions required to reach the goal.

**4. Execution Time**

Time required to find a solution.

**5. Search Effort**

Number of expanded states for BFS and number of evaluated chromosomes for evolutionary approaches.

**6. Fitness Improvement**

How the best fitness score changes across generations.

### 9.4. Experimental Methodology

For evolutionary algorithms, we will perform multiple runs with different random seeds.

We will report average execution time, average plan length and success rate.

We will also report the best and average results where appropriate.

BFS will provide an optimal solution reference for the tested scenarios.

If an evolutionary algorithm cannot solve a scenario within its generation limit, this will be reported as a failed run rather than omitted.

We will use the same stopping conditions and computational environment when comparing execution times.

---

# 10. Expected Results

We expect the following:

- BFS should find optimal solutions for the smaller test scenarios.
- Unconstrained GA may generate many invalid actions.
- Hybrid GA should generate legal action sequences.
- Genetic algorithms may require fewer explored states in some scenarios, but they are not guaranteed to outperform BFS.
- Hybrid planning should demonstrate the value of combining evolutionary search with symbolic constraints.

The experiments will determine whether these expectations are supported.

---

# 11. Technologies

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| NumPy | Numerical operations |
| Matplotlib | Performance graphs |
| Streamlit | Interactive dashboard |
| Pytest | Unit and integration testing |
| GitHub | Version control and collaboration |

No external AI API or pretrained machine learning model is required.

---

# 12. Team Organization

The project will be divided into four independent responsibilities.

### Member 1 — Yerassyl khan Akhmetov — Environment and Symbolic Planning

**Main responsibility:** Build the Blocks World environment and logical action model.

Tasks:
- Implement state representation.
- Implement block relationships.
- Implement the four basic actions.
- Define action preconditions and effects.
- Implement legal action generation.
- Implement state comparison and goal checking.
- Write unit tests for state transitions.

Deliverable: A working symbolic environment that can execute and validate actions.

### Member 2 — Raniya Ömeroğlu — Genetic Algorithm

**Main responsibility:** Implement the evolutionary algorithm.

Tasks:
- Design chromosome representation.
- Generate initial populations.
- Implement fitness evaluation.
- Implement tournament selection.
- Implement crossover.
- Implement mutation.
- Implement elitism.
- Track fitness across generations.

Deliverable: A working unconstrained evolutionary planner.

### Member 3 — Hamza Bayır — Hybrid Planner and Classical Baseline

**Main responsibility:** Implement the two remaining planning approaches.

Tasks:
- Implement BFS.
- Implement the hybrid evolutionary planner.
- Integrate the symbolic environment with genetic search.
- Implement legal action decoding.
- Compare the three approaches.
- Ensure all planners use the same state and goal definitions.

Deliverable: Three working planners that can solve the same planning problems.

### Member 4 — Ömer Kaya — Dashboard and Experimental Evaluation

**Main responsibility:** Build the interface and evaluate the algorithms.

Tasks:
- Implement the Streamlit dashboard.
- Visualize block arrangements.
- Display action sequences.
- Implement step-by-step plan execution.
- Create fitness and performance graphs.
- Run benchmark scenarios.
- Collect and present experimental results.

Deliverable: An interactive dashboard and experimental report.

---

# 13. Integration and Team Workflow

To avoid integration problems, all team members must use the same interfaces.

Suggested shared interfaces:

    State:
        get_legal_actions()
        apply_action(action)
        is_goal(goal)
        copy()

    Planner:
        solve(initial_state, goal)

    Result:
        plan
        success
        execution_time
        explored_states
        fitness_history

Development order:

**Phase 1 — Environment**

Member 1 — Yerassyl khan Akhmetov implements the symbolic model. Other members agree on the data structures and interfaces.

**Phase 2 — Planning Algorithms**

Members 2 and 3 implement GA, BFS and hybrid GA using the shared environment.

**Phase 3 — Integration**

Member 4 — Ömer Kaya connects the planners to the dashboard.

**Phase 4 — Testing**

The team tests all algorithms on the same scenarios.

**Phase 5 — Final Presentation**

Prepare the demonstration, comparison graphs and conclusions.

All source code will be maintained in one GitHub repository, with separate branches for each responsibility.

---

# 14. Project Timeline

| Phase | Work | Estimated duration |
|---|---|---|
| 1 | Environment and action model | 2 days |
| 2 | Genetic algorithm | 3 days |
| 3 | BFS and hybrid planner | 3 days |
| 4 | Dashboard and visualization | 3 days |
| 5 | Integration and testing | 2 days |
| 6 | Experiments and documentation | 2 days |

Estimated total: 15 working days.

---

# 15. Final Demonstration

During the presentation, we will demonstrate the following:

1. Show an initial block arrangement.
2. Define a target arrangement.
3. Run BFS and show its solution.
4. Run the unconstrained genetic planner and demonstrate invalid actions.
5. Run the hybrid planner and show how symbolic validation prevents illegal actions.
6. Display the evolution of fitness across generations.
7. Compare execution time, plan length and success rate.
8. Explain which approach performed better on our test scenarios.

### Final Project Objective

The final objective is to demonstrate how evolutionary algorithms can be combined with symbolic knowledge to solve automated planning problems.

Rather than relying entirely on random search, our agent uses a logical model of the environment to ensure action validity while evolution searches for effective action sequences.

The project will demonstrate both the capabilities and limitations of evolutionary planning through measurable experiments.
