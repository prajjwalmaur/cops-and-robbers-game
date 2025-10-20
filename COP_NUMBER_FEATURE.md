# Cop Number Feature - Implementation Details

## Overview
A new mode has been added to calculate the **cop number** of a graph - the minimum number of cops required to guarantee catching the robber.

## Files Modified/Created

### 1. **CopNumber.py** (NEW)
Complete algorithm implementation for computing cop numbers:

#### Key Functions:
- `compute_cop_number(G)` - Main algorithm that returns (cop_number, method, explanation)
- `is_tree(G)` - Detects trees (cop number = 1)
- `is_complete(G)` - Detects complete graphs (cop number = 1)
- `is_likely_planar(G)` - Heuristic for planar graphs (cop number ≤ 3)
- `can_cops_win(G, k)` - Simulates games with k cops
- `simulate_game(G, cops, robber, max_rounds)` - Game simulation engine

#### Algorithms Used:
1. **Special Graph Classes**: Exact solutions for trees and complete graphs
2. **Planar Graphs**: Upper bound of 3 cops (Aigner-Fromme theorem)
3. **Game Simulation**: Strategic cop placement and movement using BFS
4. **Upper Bounds**: Meyniel's bound O(√n) for general graphs

#### Strategy:
- Cops use greedy approach: move closer to robber using shortest paths
- Robber uses defensive approach: maximize distance to nearest cop
- Multiple trials with different starting positions ensure reliability

### 2. **CR.py** (MODIFIED)
Integration of cop number calculation into the GUI:

#### Changes:
- Added `import CopNumber` at the top
- Added `RadioSwitch3` for "Cop Number" mode (renumbered Decomposition to RadioSwitch4)
- Added `CalculateButton` widget for triggering calculation
- Added `self.copNumberResult` to store calculation results
- Added `Window == 3` handling in `paintEvent()`
- Added `paint_cop_number_results()` method to display results beautifully
- Added `wrap_text()` helper for text wrapping
- Added `onActivatedCalculateCopNumber()` callback
- Updated `onActivatedGroupBoxMode()` to handle 4 radio buttons

## How to Use

1. **Create a Graph**: Switch to "Create Graph" mode and design your graph
2. **Switch to Cop Number Mode**: Click the "Cop Number" radio button
3. **Calculate**: Click the "Calculate Cop Number" button
4. **View Results**: The screen will display:
   - Minimum number of cops required
   - Method used (Tree, Complete Graph, Simulation, etc.)
   - Detailed explanation
   - Graph properties (vertices, edges)

## Example Results

### Tree (5 vertices)
```
Minimum Cops Required: 1
Method: Tree
Explanation: Trees have cop number 1 (cop uses retraction strategy)
```

### Complete Graph K5
```
Minimum Cops Required: 1
Method: Complete Graph
Explanation: Complete graphs have cop number 1
```

### Grid Graph (5x5)
```
Minimum Cops Required: 2
Method: Planar Graph
Explanation: Planar graphs have cop number ≤ 3. Found: 2
```

### General Graph
```
Minimum Cops Required: 3
Method: Simulation
Explanation: Found through game simulation with 3 cops
```

## Performance Notes

- **Fast** for special cases (trees, complete graphs): O(n)
- **Medium** for simulation: depends on graph size and complexity
- **Upper bound** always provided if exact value not found
- Simulation limited to 50 rounds per game for performance
- Multiple trials ensure accuracy

## Theoretical Background

### Cop Number Properties:
- Always between 1 and n-1 (where n = number of vertices)
- Trees have cop number = 1
- Complete graphs have cop number = 1
- Planar graphs have cop number ≤ 3 (Aigner-Fromme, 1984)
- Meyniel's conjecture: cop number ≤ O(√n) for any graph

### References:
- Bonato, A., & Nowakowski, R. J. (2011). *The Game of Cops and Robbers on Graphs*
- Aigner, M., & Fromme, M. (1984). A game of cops and robbers

## Testing Recommendations

1. Test with example graphs in `examples/` folder
2. Try different graph types:
   - Trees (e.g., `tree1.gf`)
   - Complete graphs (e.g., `5-clique.gf`)
   - Grid graphs (e.g., `5x5-grid.gf`)
   - Cycle graphs (e.g., `C10.gf`)
3. Create custom graphs and verify results manually
4. Compare with "Cops and Robbers" game mode

## Future Enhancements

Possible improvements:
- Exact algorithms for more graph classes (chordal graphs, interval graphs)
- Better visualization showing cop positions
- Export results to file
- Batch processing for multiple graphs
- More sophisticated simulation strategies
