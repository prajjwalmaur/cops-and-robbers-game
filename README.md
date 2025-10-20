
# Cops and Robbers (Graph Game)

## Overview
This is a graphical Python application to play the Cops and Robbers game on graphs, explore graph theory, and visualize tree decompositions (treewidth). You can create your own graphs, play the pursuit game, and analyze strategies.

## Quick Start (Windows)

### 1. Create a Python virtual environment
```powershell
python -m venv .venv
```

### 2. Activate the environment
```powershell
.venv\Scripts\activate
```

### 3. Install dependencies
```powershell
pip install -r requirements.txt
```

### 4. (Optional) Install Graphviz for decomposition rendering
- With Chocolatey:
	```powershell
	choco install graphviz -y
	```
- Or download from [graphviz.org](https://graphviz.org/download/), run the installer, and tick "Add Graphviz to the system PATH".

### 5. Run the program
```powershell
python CR.py
```

## Usage Guide

### Modes
- **Create Graph**: Design your own graph by adding/removing vertices and edges. Use the toolbar and mouse to interact.
- **Cops and Robbers**: Play the game! User 1 selects the cop positions, then User 2 selects the robber position. Click "Catch!" to start each round.
- **Cop Number**: Calculate the minimum number of cops required to guarantee catching the robber on the current graph. This uses various graph-theoretic algorithms including:
  - Exact solutions for special graph classes (trees, complete graphs)
  - Upper bounds for planar graphs (cop number ≤ 3)
  - Simulation-based approaches for general graphs
  - Meyniel's bound for worst-case scenarios
- **Decomposition**: Visualize the tree decomposition of your graph. The app computes the treewidth and shows the decomposition as a PNG image (if Graphviz is installed).

### Import/Export
- You can import/export graphs as `.gf` files (Python pickle format) using the toolbar buttons.
- Example graphs are provided in the `examples/` folder.

### Troubleshooting
- If Decomposition mode says "Unable to render the treedecomposition":
	- Make sure Graphviz is installed and `dot.exe` is on your PATH.
	- Restart your terminal after installing Graphviz.
- If you see "approx. treewidth ≈ ..." in the debug bar, the app is using a heuristic (NetworkX) to estimate treewidth.

## Features
- Interactive graph creation and editing
- Play Cops and Robbers with configurable cop count
- Tree decomposition visualization (shows separators and treewidth)
- Import/export graphs
- Example graphs included

## Requirements
- Python 3.8+
- PyQt5
- pydot
- networkx
- Graphviz (for decomposition rendering)