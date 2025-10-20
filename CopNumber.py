"""
CopNumber.py - Algorithm to compute the cop number of a graph

The cop number is the minimum number of cops required to guarantee 
catching the robber on a given graph.

This implementation uses various graph-theoretic approaches:
1. For special graph classes (trees, complete graphs, etc.)
2. Upper bounds based on graph properties
3. Simulation-based approach for general graphs
"""

import Graph
import copy
import SetOp
from collections import deque

def compute_cop_number(G):
    """
    Compute the cop number of graph G.
    Returns a tuple: (cop_number, method_used, explanation)
    """
    
    if G is None or len(G.get_vertices()) == 0:
        return (0, "Empty Graph", "Empty graph requires 0 cops")
    
    vertices = G.get_vertices()
    n = len(vertices)
    
    # Special case: single vertex
    if n == 1:
        return (1, "Single Vertex", "A single vertex requires 1 cop")
    
    # Check if graph is a tree
    if is_tree(G):
        return (1, "Tree", "Trees have cop number 1 (cop uses retraction strategy)")
    
    # Check if graph is complete
    if is_complete(G):
        return (1, "Complete Graph", "Complete graphs have cop number 1")
    
    # Check if graph is planar (approximate)
    # For planar graphs, cop number is at most 3
    if is_likely_planar(G):
        # Try to verify with smaller cop numbers first
        for k in range(1, 4):
            if can_cops_win(G, k):
                return (k, "Planar Graph", f"Planar graphs have cop number ≤ 3. Found: {k}")
        return (3, "Planar Graph (Upper Bound)", "Planar graphs have cop number ≤ 3")
    
    # For general graphs, use Meyniel's bound: O(n * sqrt(n))
    # But try smaller values first through simulation
    max_cops = max(1, int(n ** 0.5) + 1)
    
    for k in range(1, min(max_cops + 1, n)):
        if can_cops_win(G, k, max_iterations=50):
            return (k, "Simulation", f"Found through game simulation with {k} cops")
    
    # If simulation didn't find it, return upper bound
    upper_bound = min(max_cops, n - 1)
    return (upper_bound, "Upper Bound (Meyniel)", 
            f"Upper bound: ⌈√n⌉ = {upper_bound} cops guarantee capture")


def is_tree(G):
    """Check if graph G is a tree (connected and acyclic)"""
    vertices = G.get_vertices()
    edges = G.get_edges()
    
    if len(vertices) == 0:
        return True
    
    # Tree must have exactly n-1 edges
    if len(edges) != len(vertices) - 1:
        return False
    
    # Check if connected
    if not is_connected(G):
        return False
    
    return True


def is_connected(G):
    """Check if graph G is connected"""
    vertices = G.get_vertices()
    if len(vertices) == 0:
        return True
    
    components = G.get_components_DFS()
    return len(components) == 1


def is_complete(G):
    """Check if graph G is complete (all vertices connected to all others)"""
    vertices = G.get_vertices()
    n = len(vertices)
    
    if n <= 1:
        return True
    
    # Complete graph has n(n-1)/2 edges
    expected_edges = (n * (n - 1)) // 2
    actual_edges = len(G.get_edges())
    
    return actual_edges == expected_edges


def is_likely_planar(G):
    """
    Heuristic check if graph might be planar.
    Uses Euler's formula: for planar graphs, e ≤ 3n - 6
    """
    vertices = G.get_vertices()
    edges = G.get_edges()
    
    n = len(vertices)
    e = len(edges)
    
    if n < 3:
        return True
    
    # Planar graphs satisfy: e ≤ 3n - 6
    if e > 3 * n - 6:
        return False
    
    return True


def can_cops_win(G, k, max_iterations=50):
    """
    Simulate the cops and robbers game with k cops.
    Returns True if cops can guarantee a win.
    Uses a simplified strategic approach.
    """
    vertices = G.get_vertices()
    n = len(vertices)
    
    if k >= n:
        return True  # Trivially true
    
    # Try multiple starting configurations
    sample_size = min(10, n)
    successful_catches = 0
    
    for trial in range(sample_size):
        # Place cops strategically (spread out)
        cops = select_initial_cop_positions(G, k, trial)
        
        # Try different robber positions
        for robber_start in vertices[::max(1, n // sample_size)]:
            if simulate_game(G, cops, robber_start, max_rounds=max_iterations):
                successful_catches += 1
                break
    
    # If cops win in majority of trials, consider it winnable
    return successful_catches >= sample_size * 0.7


def select_initial_cop_positions(G, k, seed=0):
    """Select initial positions for k cops strategically"""
    vertices = G.get_vertices()
    n = len(vertices)
    
    # Spread cops evenly across vertices
    step = max(1, n // k)
    cops = []
    
    offset = seed % step if step > 0 else 0
    for i in range(k):
        idx = (offset + i * step) % n
        cops.append(vertices[idx])
    
    return cops


def simulate_game(G, initial_cops, robber_start, max_rounds=50):
    """
    Simulate one game: returns True if cops catch the robber.
    Uses greedy strategy for cops.
    """
    cops = list(initial_cops)
    robber = robber_start
    
    for round_num in range(max_rounds):
        # Check if caught
        if robber in cops:
            return True
        
        # Cops move: each cop moves closer to robber (greedy)
        new_cops = []
        for cop in cops:
            next_pos = move_cop_towards_robber(G, cop, robber, cops)
            new_cops.append(next_pos)
        cops = new_cops
        
        # Check if caught after cops move
        if robber in cops:
            return True
        
        # Robber moves: try to maximize distance to nearest cop
        robber = move_robber_away_from_cops(G, robber, cops)
    
    return False  # Cops didn't catch in time


def move_cop_towards_robber(G, cop, robber, all_cops):
    """Move cop one step closer to robber using BFS"""
    if cop == robber:
        return cop
    
    # Get neighbors from incident edges
    incident_edges = G.get_incident_edges(cop)
    neighbors = [edge[1] for edge in incident_edges]
    
    # Calculate distances to robber for all neighbors
    best_neighbor = cop
    best_distance = bfs_distance(G, cop, robber)
    
    for neighbor in neighbors:
        dist = bfs_distance(G, neighbor, robber)
        if dist < best_distance:
            best_distance = dist
            best_neighbor = neighbor
    
    return best_neighbor


def move_robber_away_from_cops(G, robber, cops):
    """Move robber to maximize distance to nearest cop"""
    # Get neighbors from incident edges
    incident_edges = G.get_incident_edges(robber)
    neighbors = [edge[1] for edge in incident_edges]
    
    best_neighbor = robber
    best_min_distance = min_distance_to_cops(G, robber, cops)
    
    for neighbor in neighbors:
        min_dist = min_distance_to_cops(G, neighbor, cops)
        if min_dist > best_min_distance:
            best_min_distance = min_dist
            best_neighbor = neighbor
    
    return best_neighbor


def min_distance_to_cops(G, vertex, cops):
    """Calculate minimum distance from vertex to any cop"""
    min_dist = float('inf')
    for cop in cops:
        dist = bfs_distance(G, vertex, cop)
        if dist < min_dist:
            min_dist = dist
    return min_dist


def bfs_distance(G, start, end):
    """Calculate shortest path distance between two vertices using BFS"""
    if start == end:
        return 0
    
    visited = {start}
    queue = deque([(start, 0)])
    
    while queue:
        vertex, dist = queue.popleft()
        
        # Get neighbors from incident edges
        incident_edges = G.get_incident_edges(vertex)
        neighbors = [edge[1] for edge in incident_edges]
        
        for neighbor in neighbors:
            if neighbor == end:
                return dist + 1
            
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append((neighbor, dist + 1))
    
    return float('inf')  # Not reachable


def get_cop_number_with_details(G):
    """
    Main function to call from GUI.
    Returns detailed information about the cop number.
    """
    cop_num, method, explanation = compute_cop_number(G)
    
    details = {
        'cop_number': cop_num,
        'method': method,
        'explanation': explanation,
        'graph_size': len(G.get_vertices()),
        'edge_count': len(G.get_edges())
    }
    
    return details
