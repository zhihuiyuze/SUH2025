#!/usr/bin/env python3
"""
Simple routing test to isolate the issue
"""

import sys
sys.path.append('.')

import osmnx as ox
import networkx as nx

def simple_routing_test():
    """Simple test to identify the routing issue"""
    
    print("Simple routing test...")
    
    try:
        # Download road network
        G = ox.graph_from_place("Abu Dhabi, United Arab Emirates", network_type='walk')
        print(f"Downloaded graph: {type(G)}")
        
        # Convert to undirected
        G = ox.convert.to_undirected(G)
        print(f"Converted graph: {type(G)}")
        
        # Test coordinates
        origin = (24.4539, 54.3773)
        destination = (24.4648, 54.4669)
        
        # Find nearest nodes
        origin_node = ox.nearest_nodes(G, origin[1], origin[0])
        dest_node = ox.nearest_nodes(G, destination[1], destination[0])
        
        print(f"Origin node: {origin_node}, type: {type(origin_node)}")
        print(f"Dest node: {dest_node}, type: {type(dest_node)}")
        
        # Simple shortest path
        route = nx.shortest_path(G, origin_node, dest_node)
        print(f"Route found: {len(route)} nodes")
        
        # Test with weights
        def simple_weight(u, v, d):
            return d.get('length', 100)
        
        route_weighted = nx.dijkstra_path(G, origin_node, dest_node, weight=simple_weight)
        print(f"Weighted route found: {len(route_weighted)} nodes")
        
        return True
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = simple_routing_test()
    if success:
        print("✓ Simple routing test passed!")
    else:
        print("✗ Simple routing test failed!")