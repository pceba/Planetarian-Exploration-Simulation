# Autonomous Planetary Exploration Simulation (AI & DES)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

This project implements a **Discrete Event Simulation (DES)** in `SimPy` to model the autonomous exploration of a planetary surface by a fleet of rovers. Each rover uses AI pathfinding strategies to maximize resource collection (**Water**, **Minerals**) while minimizing rover loss due to environmental hazards (**Obstacles**, **Accidents**).

## Authors

- Pablo Ceballos Arenas
- Nicolás Mangas Álvarez
- Raúl Salas Genero

## Main Objectives

1. **Reproducible Design:** Implement a hierarchical three-level seed system (Global, Planet, Exploration) so every simulation run can be exactly replicated.
2. **Systematic Testing:** Use the Cartesian Product of hazard and resource probability distributions to systematically evaluate **27 unique planet configurations**.
3. **AI Evaluation:** Compare resource-collection efficiency and fleet survival rates between **Dijkstra + DFS** and **Particle Swarm Optimization (PSO)**.

## Technical Implementation

### Core Components

| Component | File | Purpose |
| :--- | :--- | :--- |
| **Planet** | `src/planet.py` | Generates the toroidal grid, manages cell types (Water, Mineral, Obstacle, Accident), and handles seed-controlled map generation. |
| **Rover** | `src/rover.py` | Implements the autonomous agent with a three-state machine (`EXPLORING`, `GATHERING`, `LOST`) and toroidal movement. |
| **Controller** | `src/sim.py` | Manages the `Fleet`, coordinates SimPy processes, iterates across probability combinations, and exports results to `results.csv`. |

### AI Pathfinding Algorithms

| Strategy | Type | Mechanism | Key Feature |
| :--- | :--- | :--- | :--- |
| **Dijkstra + DFS** | Heuristic Search | Evaluates paths visiting the maximum number of resource nodes within a step budget using DFS traversal. | Effective for exploiting dense clusters of nearby resources. |
| **PSO** | Swarm Intelligence | Simulates candidate movement sequences and optimizes routes via a fitness score rewarding resources and penalizing hazards. | Resilient in highly stochastic hazard environments. |

## Key Findings (from `notebooks/analysis.ipynb`)

1. **Algorithm Efficiency:** **PSO** gathers more resources on average than the Dijkstra + DFS heuristic, especially across mid- and high-complexity planetary configurations.
2. **Rover Survival:** While both strategies remain stable overall, **Dijkstra + DFS** shows higher peaks in rover loss under elevated accident probabilities.
3. **Primary Driver:** Total resource yield is driven predominantly by initial planetary resource density rather than pathfinding strategy alone.

## Repository Structure

```text
Planetarian-Exploration-Simulation/
├── src/
│   ├── planet.py           # Toroidal environment & seeded generation
│   ├── rover.py            # Autonomous rover state machine & pathfinding (Dijkstra+DFS, PSO)
│   └── sim.py              # Fleet controller & SimPy experiment runner
├── data/
│   └── results.csv         # Aggregated simulation outputs
├── notebooks/
│   └── analysis.ipynb      # Exploratory analysis & statistical comparison plots
├── presentation/
│   └── presentation.pdf    # Project slides
└── requirements.txt        # Python dependencies
```

## Getting Started

```bash
git clone https://github.com/pceba/Planetarian-Exploration-Simulation.git
cd Planetarian-Exploration-Simulation

python -m venv .venv
pip install -r requirements.txt

# Run the simulation (writes results.csv)
python src/sim.py

# Open the analysis notebook
jupyter notebook notebooks/analysis.ipynb
```

See the full slide deck in [presentation/presentation.pdf](presentation/presentation.pdf).

## License

[MIT](LICENSE)