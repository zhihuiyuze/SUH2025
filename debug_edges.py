#!/usr/bin/env python3
"""
Debug edge iteration
"""

import sys
sys.path.append('.')

import osmnx as ox

def debug_edges():
    """Debug the edge iteration"""
    
    print("Debugging edge iteration...")
    
    # Download road network
    G = ox.graph_from_place("Abu Dhabi, United Arab Emirates", network_type='walk')
    G = ox.convert.to_undirected(G)
    
    print(f"Graph type: {type(G)}")
    
    # Check different edge iteration methods
    print("\nMethod 1: edges(data=True)")
    for i, edge in enumerate(G.edges(data=True)):
        print(f"Edge {i}: {edge}")
        if i >= 2:
            break
    
    print("\nMethod 2: edges(keys=True, data=True)")
    for i, edge in enumerate(G.edges(keys=True, data=True)):
        print(f"Edge {i}: {edge}")
        if i >= 2:
            break
    
    print("\nMethod 3: edges()")
    for i, edge in enumerate(G.edges()):
        print(f"Edge {i}: {edge}")
        if i >= 2:
            break

if __name__ == "__main__":
    debug_edges()