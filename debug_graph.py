#!/usr/bin/env python3
"""
Debug script to examine the road graph structure
"""

import sys
sys.path.append('.')

from main import LandsatProcessor, RouteOptimizer
import osmnx as ox

def debug_road_graph():
    """Debug the road graph structure"""
    
    print("Debugging road graph...")
    
    # Initialize components
    landsat_proc = LandsatProcessor()
    route_opt = RouteOptimizer(landsat_proc)
    
    # Download road network
    try:
        route_opt.download_road_network("Abu Dhabi, United Arab Emirates")
        print(f"Graph type: {type(route_opt.road_graph)}")
        print(f"Number of nodes: {len(route_opt.road_graph.nodes)}")
        print(f"Number of edges: {len(route_opt.road_graph.edges)}")
        
        # Check first few nodes
        nodes = list(route_opt.road_graph.nodes(data=True))[:5]
        print(f"Sample nodes: {nodes}")
        
        # Check edges
        edges = list(route_opt.road_graph.edges(data=True))[:5]
        print(f"Sample edges: {edges}")
        
        # Test nearest nodes function
        origin = (24.4539, 54.3773)
        print(f"Testing nearest_nodes for {origin}")
        
        try:
            nearest = ox.nearest_nodes(route_opt.road_graph, origin[1], origin[0])
            print(f"Nearest node: {nearest}, type: {type(nearest)}")
            
            # If it's a list, check its contents
            if isinstance(nearest, list):
                print(f"List contents: {nearest}")
                if len(nearest) > 0:
                    print(f"First element type: {type(nearest[0])}")
            
        except Exception as e:
            print(f"Error with nearest_nodes: {e}")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    debug_road_graph()