# Quick Start Guide - Cop Number Feature

## How to Use the Cop Number Calculator

### Step 1: Launch the Application
```powershell
python CR.py
```

### Step 2: Create or Load a Graph

**Option A: Create a New Graph**
1. Click "Add Graph" button (toolbar)
2. Make sure "Create Graph" mode is selected (left panel)
3. Click on the canvas to add vertices
4. Click "Create Edges" button
5. Click two vertices to connect them with an edge
6. Repeat until your graph is complete

**Option B: Load an Example Graph**
1. Click "Import from GF" button
2. Navigate to the `examples/` folder
3. Select a graph file (e.g., `tree1.gf`, `5x5-grid.gf`, `C10.gf`)

### Step 3: Switch to Cop Number Mode
1. In the left panel, click the radio button "**Cop Number**"
2. You'll see the graph displayed with a "Calculate Cop Number" button

### Step 4: Calculate
1. Click the "**Calculate Cop Number**" button
2. Wait a moment while the algorithm runs
3. Results will appear on the screen showing:
   - **Minimum cops required** (large green number)
   - **Method used** (how it was calculated)
   - **Detailed explanation** (why this number of cops is sufficient)
   - **Graph statistics** (vertices and edges)

### Example Workflows

#### Example 1: Tree Graph
```
1. Load "tree1.gf"
2. Switch to "Cop Number" mode
3. Click "Calculate Cop Number"
4. Result: 1 cop (trees always need only 1 cop)
```

#### Example 2: Complete Graph
```
1. Load "5-clique.gf"
2. Switch to "Cop Number" mode
3. Click "Calculate Cop Number"
4. Result: 1 cop (complete graphs need only 1 cop)
```

#### Example 3: Grid Graph
```
1. Load "5x5-grid.gf"
2. Switch to "Cop Number" mode
3. Click "Calculate Cop Number"
4. Result: 2 cops (grids are planar, need ≤ 3 cops)
```

#### Example 4: Cycle Graph
```
1. Load "C10.gf"
2. Switch to "Cop Number" mode
3. Click "Calculate Cop Number"
4. Result: 2 cops (cycles Cn with n≥4 need 2 cops; K3 needs 1)
```

### Understanding the Results

**Method Types:**
- **Tree**: Graph is a tree → cop number = 1
- **Complete Graph**: All vertices connected → cop number = 1  
- **Planar Graph**: Can be drawn without edge crossings → cop number ≤ 3
- **Simulation**: Used strategic game simulation to find minimum
- **Upper Bound (Meyniel)**: Theoretical upper bound when exact value not found

**Cop Number Ranges:**
- **1 cop**: Trees, complete graphs, paths, triangle (K3)
- **2-3 cops**: Most planar graphs, grids, small dense graphs
- **More cops**: Complex graphs, larger dense graphs

### Tips
- Try creating your own custom graphs and see how structure affects cop number
- Compare the cop number result with actually playing the game in "Cops and Robbers" mode
- Simpler, more connected graphs usually need fewer cops
- Sparse graphs with many vertices might need more cops

### Troubleshooting
- **"Please create a graph first!"**: You need to have at least one graph loaded
- **Calculation takes long**: Large graphs (>50 vertices) may take several seconds
- **Result seems wrong**: For very large or complex graphs, the algorithm gives an upper bound

### Theory Behind the Numbers

The **cop number** c(G) of a graph G is the minimum number of cops needed to guarantee catching the robber, assuming both players play optimally.

**Key Facts:**
- For any graph with n vertices: 1 ≤ c(G) ≤ n-1
- Trees have cop number 1
- Complete graphs have cop number 1
- Planar graphs have cop number at most 3 (Aigner-Fromme Theorem)
- Meyniel's conjecture: c(G) ≤ O(√n) for any connected graph

**Why it matters:**
- Measures how "chaseable" a graph is
- Related to graph structure and connectivity
- Applications in network security, surveillance, pursuit-evasion games
