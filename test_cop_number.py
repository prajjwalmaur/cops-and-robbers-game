"""
Test script for CopNumber.py algorithm
"""

import Graph
import CopNumber

def test_tree():
    """Test cop number for a tree"""
    print("Test 1: Tree Graph")
    G = Graph.Graph()
    # Create a tree: 1-2-3-4-5
    for i in range(1, 6):
        G.add_vertex(i)
    G.add_edge(1, 2)
    G.add_edge(2, 3)
    G.add_edge(3, 4)
    G.add_edge(4, 5)
    
    result = CopNumber.get_cop_number_with_details(G)
    print(f"  Cop Number: {result['cop_number']}")
    print(f"  Method: {result['method']}")
    print(f"  Explanation: {result['explanation']}")
    assert result['cop_number'] == 1, "Tree should have cop number 1"
    print("  ✓ PASSED\n")

def test_complete_graph():
    """Test cop number for a complete graph"""
    print("Test 2: Complete Graph K5")
    G = Graph.Graph()
    # Create K5 (complete graph with 5 vertices)
    for i in range(1, 6):
        G.add_vertex(i)
    for i in range(1, 6):
        for j in range(i+1, 6):
            G.add_edge(i, j)
    
    result = CopNumber.get_cop_number_with_details(G)
    print(f"  Cop Number: {result['cop_number']}")
    print(f"  Method: {result['method']}")
    print(f"  Explanation: {result['explanation']}")
    assert result['cop_number'] == 1, "Complete graph should have cop number 1"
    print("  ✓ PASSED\n")

def test_cycle():
    """Test cop number for a cycle"""
    print("Test 3: Cycle C6")
    G = Graph.Graph()
    # Create C6 (cycle with 6 vertices)
    for i in range(1, 7):
        G.add_vertex(i)
    for i in range(1, 6):
        G.add_edge(i, i+1)
    G.add_edge(6, 1)
    
    result = CopNumber.get_cop_number_with_details(G)
    print(f"  Cop Number: {result['cop_number']}")
    print(f"  Method: {result['method']}")
    print(f"  Explanation: {result['explanation']}")
    # Cycles have cop number 1 (they are planar and simple)
    assert result['cop_number'] <= 3, "Cycle should have cop number ≤ 3"
    print("  ✓ PASSED\n")

def test_grid():
    """Test cop number for a small grid"""
    print("Test 4: 3x3 Grid")
    G = Graph.Graph()
    # Create 3x3 grid
    vertices = {}
    idx = 1
    for i in range(3):
        for j in range(3):
            vertices[(i,j)] = idx
            G.add_vertex(idx)
            idx += 1
    
    # Add horizontal edges
    for i in range(3):
        for j in range(2):
            G.add_edge(vertices[(i,j)], vertices[(i,j+1)])
    
    # Add vertical edges
    for i in range(2):
        for j in range(3):
            G.add_edge(vertices[(i,j)], vertices[(i+1,j)])
    
    result = CopNumber.get_cop_number_with_details(G)
    print(f"  Cop Number: {result['cop_number']}")
    print(f"  Method: {result['method']}")
    print(f"  Explanation: {result['explanation']}")
    # Grids are planar, so cop number ≤ 3
    assert result['cop_number'] <= 3, "3x3 grid should have cop number ≤ 3"
    print("  ✓ PASSED\n")

def test_empty_graph():
    """Test cop number for empty graph"""
    print("Test 5: Empty Graph")
    G = Graph.Graph()
    
    result = CopNumber.get_cop_number_with_details(G)
    print(f"  Cop Number: {result['cop_number']}")
    print(f"  Method: {result['method']}")
    print(f"  Explanation: {result['explanation']}")
    assert result['cop_number'] == 0, "Empty graph should have cop number 0"
    print("  ✓ PASSED\n")

if __name__ == "__main__":
    print("=" * 60)
    print("CopNumber Algorithm Tests")
    print("=" * 60 + "\n")
    
    try:
        test_empty_graph()
        test_tree()
        test_complete_graph()
        test_cycle()
        test_grid()
        
        print("=" * 60)
        print("ALL TESTS PASSED! ✓")
        print("=" * 60)
    except AssertionError as e:
        print(f"\n✗ TEST FAILED: {e}")
    except Exception as e:
        print(f"\n✗ ERROR: {e}")
        import traceback
        traceback.print_exc()
