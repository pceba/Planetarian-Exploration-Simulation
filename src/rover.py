import numpy as np
from enum import Enum
import planet

class RoverState(Enum):
    """Enumeration representing the possible states of a rover
    
    States:
    EXPLORING: Rover is moving and searching for resources
    GATHERING: Rover is collecting resources from the cell it is in
    LOST: Rover has had an accident and it got lost
    """
    EXPLORING = 1
    GATHERING = 2
    LOST = 3

class Particle:
    """Represents a candidate solution in Particle Swarm Optimization (PSO).
    
    
    Attributes:
        position (ndarray): Current solution as movement sequence ('N','S','E','W')
        velocity (ndarray): Velocity values for each movement step 
        best_position (ndarray): Best solution found by this particle
        best_fitness (float): Fitness value of best_position 
    """
    def __init__(self, num_steps):
        """Initialize a particle with random position and velocity.
        
        Args:
            num_steps: Length of the movement sequence to generate
        """
        self.position = np.random.choice(['N','S','E','W'], size=num_steps)
        self.velocity = np.random.rand(num_steps)
        self.best_position = self.position.copy()
        self.best_fitness = -np.inf

class PSOOptimizer:
    """Implements Particle Swarm Optimization for planning the rover path.
    
    Attributes:
        num_particles (int): Size of the particle swarm
        num_steps (int): Length of movement sequences
        max_iter (int): Maximum optimization iterations
        particles (list[Particle]): Swarm population
        global_best_position (ndarray): Best solution found by any particle
        global_best_fitness (float): Fitness of global best solution
        resources (dict): Available resources 
        accidents (set): Accident coordinates 
        obstacles (set): Obstacle coordinates 
    """
    def __init__(self, num_particles, num_steps, max_iter, scan, start_pos, planet_width, planet_height):
        """Initialize PSO optimizer with problem parameters.
        
        Args:
            num_particles: Number of particles in the swarm
            num_steps: Length of movement sequences to optimize
            max_iter: Maximum optimization iterations
            scan: Planet scan data
            start_pos: Rover's initial position
            planet_width: Planet width
            planet_height: Planet height
        """
        self.num_particles = num_particles
        self.num_steps = num_steps
        self.max_iter = max_iter
        self.scan = scan
        self.start_pos = np.array(start_pos)
        self.planet_width = planet_width
        self.planet_height = planet_height
        self.particles = [Particle(num_steps) for _ in range(num_particles)]
        self.global_best_position = None
        self.global_best_fitness = -np.inf
        self.resources = { (x,y):t for (x,y,t) in [v for v in scan.values()] if t in ['W','M']}
        self.accidents = { (x,y) for (x,y,t) in [v for v in scan.values()] if t == 'A'}
        self.obstacles = { (x,y) for (x,y,t) in [v for v in scan.values()] if t == 'O'}

    def evaluate_fitness(self, particle):
        """Calculate fitness score for a solution.
        
        Rules we thought about:
        - +10 for new water cells
        - +15 for new mineral cells
        - -20 for accident cells
        - -5 for obstacle cells
        
        Args:
            particle: Particle to evaluate
            
        Returns:
            float: Fitness score
        """
        current_pos = self.start_pos.copy()
        fitness = 0
        visited = set()
        for step in particle.position:
            # Apply movement
            move = {'N': (0,1), 'S': (0,-1), 'E': (1,0), 'W': (-1,0)}.get(step, (0,0))
            current_pos = (current_pos + move) % [self.planet_width, self.planet_height]
            x, y = current_pos
            
            # Collect resources
            if (x,y) in self.resources:
                t = self.resources[(x,y)]
                if (x,y) not in visited:
                    fitness += 10 if t == 'W' else 15  # Priorizar minerales
                    visited.add((x,y))
            
            # Penalize for accidents or obstacles
            if (x,y) in self.accidents:
                fitness -= 20
            elif (x,y) in self.obstacles:
                fitness -= 5
                
        return fitness

    def optimize(self):
        """Execute PSO optimization process.
        
        Returns:
            list: Optimized movement sequence
        """
        for _ in range(self.max_iter):
             # Evaluation phase
            for particle in self.particles:
                fitness = self.evaluate_fitness(particle)

                # Update personal best
                if fitness > particle.best_fitness:
                    particle.best_position = particle.position.copy()
                    particle.best_fitness = fitness

                # Update global best
                if fitness > self.global_best_fitness:
                    self.global_best_position = particle.position.copy()
                    self.global_best_fitness = fitness
            
            # Update phase
            for particle in self.particles:
                for i in range(self.num_steps):
                    # Velocity update rules
                    if np.random.rand() < 0.7:  # Inercia 70%
                        continue
                    if np.random.rand() < 0.5:  # Personal best
                        particle.position[i] = particle.best_position[i]
                    else:  # Global best
                        particle.position[i] = self.global_best_position[i]
        
        return list(self.global_best_position)

class Rover:
    """Class representing an exploration rover with movement and resource collection capabilities.

    Attributes:
        id (int): Unique identifier for the rover
        planet (Planet): Reference to the planet being explored
        location (ndarray): Current (x,y) coordinates of the rover
        state (RoverState): Current operational state (EXPLORING/GATHERING/LOST)
        load (dict): Dictionary tracking collected resources 
        findings_locations (dict): Records locations where resources were found 
        scan (dict): Last scan data of the planet's resources
        route (list): Planned movement path
    """
    def __init__(self, rover_id: int, planet:planet, width: int, height: int):
        """Initialize a rover with starting position and empty load.
        
        Args:
            rover_id: Unique identifier
            planet: Planet where the rover operates
            width: Initial x-coordinate position
            height: Initial y-coordinate position
        """
        initial_location = (width, height)
        self.id = rover_id
        self.planet = planet
        self.location = np.array(initial_location)
        self.state = RoverState.EXPLORING
        self.load = {"WATER": 0, "MINERAL": 0}
        self.findings_locations = {"WATER": [], "MINERAL": []}
        self.scan = {}
        self.route = []

    def move(self, direction: str) -> bool:
        """Move the rover in one of four cardinal directions with toroidal wrapping.
        
        Args:
            direction: Movement direction ('North', 'South', 'East', or 'West')
            
        Returns:
            bool: True if movement was successful, False if rover is blocked by obstacle
            
        """
        movements = {'N': (0, 1), 'S': (0, -1), 'E': (1, 0), 'W': (-1, 0)}
        dx, dy = movements[direction]
        new_location = (self.location + np.array([dx, dy])) % [self.planet.width, self.planet.height]
        
        if self.planet.get_cell(new_location) == planet.CellType.OBSTACLE:
            return False
        
        self.location = new_location
        self._update_state()
        return True
    
    def gather(self):
        """Collect resources from current cell if available and update load.
        
        Functions:
            - Increments load
            - Marks cell as empty after gathering
            - Saves collection location
        """
        cell = self.planet.get_cell(self.location)
        if cell == planet.CellType.WATER:
            self.load["WATER"] += 1
            self.planet.empty_cell(self.location)
            self.findings_locations["WATER"].append(self.location)
        elif cell == planet.CellType.MINERAL:
            self.load["MINERAL"] += 1
            self.planet.empty_cell(self.location)
            self.findings_locations["MINERAL"].append(self.location)
    
    def _update_state(self):
        """Internal method to update rover state based on current cell content.

        - Sets GATHERING state when the rover is on resource cells
        - Set LOST state when the rover faced an accident
        - Default: Set EXPLORING state
        """
        cell = self.planet.get_cell(self.location)
        if cell == planet.CellType.WATER or cell == planet.CellType.MINERAL:
            self.state = RoverState.GATHERING
        elif cell == planet.CellType.ACCIDENT:
            self.state = RoverState.LOST
        else:
            self.state = RoverState.EXPLORING
    
    def dijkstra_path(self, scan, max_movements):
        """Generate a path using a Dijkstra algorithm combined with DFS
        
        Args:
            scan: Dictionary of scanned resources in format {'node_name': (x, y, type)}
            max_movements: Maximum allowed movements for the path
            
        Returns:
            list: Sequence of movement commands ('N','S','E','W')
            
        Note:
            The code prioritizes for the path:
            1- Visiting maximum resource nodes (WATER/MINERAL)
            2- Avoiding obstacles
            3- Minimizing Manhattan distance between nodes
        """
        def is_valid(type):
            return type == "M" or type == "W"

        def is_obstacle(type):
            return type == "O"
        
        def path_movements(path):
                """Converts coordinate path to movement commands."""
                movements = []
                for i in range(len(path) - 1):
                    x1, y1 = path[i]
                    x2, y2 = path[i + 1]
                    if x2 > x1:
                        movements.append('E')
                    elif x2 < x1:
                        movements.append('W')
                    elif y2 > y1:
                        movements.append('N')
                    elif y2 < y1:
                        movements.append('S')
                return movements
            
        # Building graph representation
        positions = {"Start": self.location}
        types = {"Start": "S"}  # S para Start
        for name, (x, y, type) in scan.items():
            positions[name] = (x, y)
            types[name] = type

        neighbours = {name: [] for name in positions if not is_obstacle(types[name])}

        # Create connections using Manhattan distance
        for n1 in neighbours:
            for n2 in neighbours:
                if n1 != n2:
                    dist = abs(positions[n1][0] - positions[n2][0]) + abs(positions[n1][1] - positions[n2][1])
                    if dist <= max_movements:
                        neighbours[n1].append((n2, dist))

        # DFS path creating
        best_path = []
        max_nodes_visited = -1

        stack = [("Start", ["Start"], 0, set())]  # (actuan node, path, used movements, visited nodes)

        while stack:
            actual, path, movements, visited = stack.pop()
            new_visited = set(visited)
            if actual != "Start" and is_valid(types[actual]):
                new_visited.add(actual)

            if len(new_visited) > max_nodes_visited:
                max_nodes_visited = len(new_visited)
                best_path = path[:]

            # We sort neighbours by distance to go in depth with the nearest ones
            for neighbour, cost in sorted(neighbours[actual], key=lambda x: x[1], reverse=True):
                if neighbour not in path and movements + cost <= max_movements:
                    stack.append((neighbour, path + [neighbour], movements + cost, new_visited))

        # Converting names to positions to return
        return path_movements([positions[name] for name in best_path if name != "Start"])

    def pso_path(self, scan, max_movements):
        """Generate optimal path using Particle Swarm Optimization (PSO).
        
        Args:
            scan: Dictionary of scanned resources in format {'node_name': (x, y, type)}
            max_movements: Maximum nomber of movements for the path
            
        Returns:
            list: Optimized path of movement commands ('N','S','E','W')
            
        Note:
            Uses PSO with parameters:
            - 30 particles
            - 50 iterations
            - Fitness function that rewards resource collection and penalizes accidents and obstacles
        """
        optimizer = PSOOptimizer(
            num_particles=30,
            num_steps=max_movements,
            max_iter=50,
            scan=scan,
            start_pos=self.location,
            planet_width=self.planet.width,
            planet_height=self.planet.height
        )
        return optimizer.optimize()

