# Autonomous Planetary Exploration Simulation (AI & DES)

This project implements a Discrete Event Simulation (DES) to model the autonomous exploration of a planetary surface by a fleet of rovers. The rovers are equipped with Artificial Intelligence (AI) pathfinding algorithms to maximize resource collection (Water, Minerals) while minimizing rover loss due to hazards (Obstacles, Accidents).

##  Authors
* Pablo Ceballos Arenas 
* Nicolás Mangas Álvarez 
* Raúl Salas Genero 

##  Main Objectives
1.  **Reproducible Design:** Implement a hierarchical three-level seed system (Global, Planet, Exploration) to ensure every experiment can be exactly replicated.
2.  **Systematic Testing:** Use the **Cartesian Product** of probability distributions to systematically test 27 unique planet configurations.
3.  **AI Evaluation:** Analyze the efficiency and survival rates of two main pathfinding strategies: **Dijkstra + DFS** and **Particle Swarm Optimization (PSO)**.

##  Technical Implementation

### Core Components
| Component | File | Purpose |
| **Planet** | `src/planet.py` | Generates the toroidal grid, manages cell types (Water, Mineral, Obstacle, Accident) and implements seed-controlled generation. |
| **Rover** | `src/rover.py` | Implements the autonomous agent with a three-state system (**EXPLORING**, **GATHERING**, **LOST**) and toroidal movement. |
| **Controller** | `src/sim.py` | Manages the `Fleet`, coordinates the SimPy processes, generates probability combinations, and aggregates results to `results.csv`. |

### AI Pathfinding Algorithms
The rovers choose between two pathfinding methods:

| Strategy | Type | Mechanism | Key Feature |
| **Dijkstra + DFS** | Heuristic Search | Adapted to evaluate paths that visit the **maximum number of resource nodes** within a limited number of steps. It uses Depth-First Search (DFS) logic for traversal. | Optimal for discovering groups of nearby resources. |
| **PSO** | Swarm Intelligence | Simulates multiple candidate movement sequences, optimizing routes based on a **fitness score** (rewarding resource collection, penalizing hazards). | Effective in highly stochastic environments. |

## Key Findings (from `analysis.ipynb`)

1.  **Algorithm Efficiency:** The **PSO** algorithm generally tends to gather **more resources on average** compared to the Dijkstra+DFS heuristic, particularly on mid and later planets.
2.  **Rover Survival:** While both algorithms are generally stable, the **Dijkstra+DFS** heuristic showed **higher peaks in rover loss** in certain environments, suggesting it may be more vulnerable to high accident probabilities.
3.  **Core Driver:** Resource collection yield is **primarily dependent on the initial resource availability** generated on the planet, not merely the pathfinding algorithm.

