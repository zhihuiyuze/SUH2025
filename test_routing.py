#!/usr/bin/env python3
"""
Test script for route optimization functionality
"""

import sys
sys.path.append('.')

from main import LandsatProcessor, RouteOptimizer
import numpy as np

def test_route_optimization():
    """Test route optimization with real data"""
    
    print("Testing route optimization...")
    
    # Initialize components
    landsat_proc = LandsatProcessor()
    route_opt = RouteOptimizer(landsat_proc)
    
    # Test coordinates (Corniche to Marina Mall)
    origin = (24.4539, 54.3773)
    destination = (24.4648, 54.4669)
    
    try:
        # Try to download real road network
        print("Attempting to download OSM road network...")
        route_opt.download_road_network("Abu Dhabi, United Arab Emirates")
        
        if route_opt.road_graph is not None:
            print(f"✓ Road network downloaded: {len(route_opt.road_graph.nodes)} nodes, {len(route_opt.road_graph.edges)} edges")
        else:
            print("! Using test network instead")
        
    except Exception as e:
        print(f"! Network download failed, using test network: {e}")
        route_opt._create_test_network()
    
    # Test seasonal route calculation
    months = ["January", "August"]
    routes = {}
    
    for month in months:
        try:
            print(f"\nCalculating route for {month} 2025...")
            route_data = route_opt.calculate_seasonal_route(origin, destination, month, 2025)
            
            if route_data:
                routes[month] = route_data
                print(f"✓ {month} route calculated:")
                print(f"  Distance: {route_data['length_m']/1000:.2f} km")
                print(f"  Nodes: {len(route_data['route'])}")
                print(f"  Weights: {route_data['weights']}")
                
                # Show temperature info
                lst_data = route_data['processed_data']['lst']
                avg_temp = np.mean(lst_data[lst_data > -100])
                print(f"  Average temperature: {avg_temp:.1f}°C")
                
                # Show vegetation info
                ndvi_data = route_data['processed_data']['ndvi']
                avg_ndvi = np.mean(ndvi_data)
                print(f"  Average NDVI: {avg_ndvi:.3f}")
                
            else:
                print(f"✗ Failed to calculate route for {month}")
                
        except Exception as e:
            print(f"✗ Error calculating {month} route: {e}")
    
    # Compare routes if both calculated
    if len(routes) == 2:
        jan_data = routes["January"]
        aug_data = routes["August"]
        
        print(f"\n📊 Seasonal Route Comparison:")
        print(f"January vs August:")
        print(f"  Distance: {jan_data['length_m']/1000:.2f} km vs {aug_data['length_m']/1000:.2f} km")
        
        jan_temp = np.mean(jan_data['processed_data']['lst'][jan_data['processed_data']['lst'] > -100])
        aug_temp = np.mean(aug_data['processed_data']['lst'][aug_data['processed_data']['lst'] > -100])
        
        print(f"  Temperature: {jan_temp:.1f}°C vs {aug_temp:.1f}°C")
        
        jan_ndvi = np.mean(jan_data['processed_data']['ndvi'])
        aug_ndvi = np.mean(aug_data['processed_data']['ndvi'])
        
        print(f"  Vegetation: {jan_ndvi:.3f} vs {aug_ndvi:.3f}")
        
        print(f"  Weight differences:")
        print(f"    January: {jan_data['weights']}")
        print(f"    August: {aug_data['weights']}")
    
    return len(routes) > 0

if __name__ == "__main__":
    success = test_route_optimization()
    if success:
        print("\n🎉 Route optimization test completed!")
    else:
        print("\n❌ Route optimization test failed!")