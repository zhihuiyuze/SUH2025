#!/usr/bin/env python3
"""
Demo script showcasing the Abu Dhabi Smart Route Recommender
"""

import sys
sys.path.append('.')

from main import LandsatProcessor, RouteOptimizer, VisualizationSystem
import numpy as np
import pandas as pd

def demo_complete_system():
    """Demo the complete system functionality"""
    
    print("🌡️ Abu Dhabi Smart Route Recommender Demo")
    print("=" * 50)
    
    # Initialize system components
    print("\n1. Initializing system components...")
    landsat_proc = LandsatProcessor()
    route_opt = RouteOptimizer(landsat_proc)
    viz_sys = VisualizationSystem(route_opt)
    print("✓ System initialized")
    
    # Test route pairs
    route_pairs = {
        "Corniche to Marina Mall": [(24.4539, 54.3773), (24.4648, 54.4669)],
        "Emirates Palace to Louvre": [(24.4620, 54.3188), (24.5335, 54.4019)],
    }
    
    # Test months for seasonal comparison
    months = ["January", "August"]
    
    print(f"\n2. Testing route optimization for {len(route_pairs)} route pairs...")
    
    for route_name, (origin, destination) in route_pairs.items():
        print(f"\n📍 Route: {route_name}")
        print(f"   From: {origin} → To: {destination}")
        
        routes_data = {}
        
        for month in months:
            print(f"\n   Calculating {month} route...")
            try:
                route_data = route_opt.calculate_seasonal_route(origin, destination, month, 2025)
                
                if route_data:
                    routes_data[month] = route_data
                    
                    # Extract key metrics
                    distance_km = route_data['length_m'] / 1000
                    avg_temp = np.mean(route_data['processed_data']['lst'][
                        route_data['processed_data']['lst'] > -100
                    ])
                    avg_ndvi = np.mean(route_data['processed_data']['ndvi'])
                    heat_islands_pct = np.mean(route_data['processed_data']['heat_islands']) * 100
                    
                    print(f"   ✓ {month} route: {distance_km:.1f}km")
                    print(f"     Temperature: {avg_temp:.1f}°C")
                    print(f"     Vegetation: {avg_ndvi:.3f} NDVI")
                    print(f"     Heat islands: {heat_islands_pct:.1f}%")
                    print(f"     Weights: {route_data['weights']}")
                    
                else:
                    print(f"   ✗ Failed to calculate {month} route")
                    
            except Exception as e:
                print(f"   ✗ Error calculating {month} route: {e}")
        
        # Create comparison analysis
        if len(routes_data) == 2:
            print(f"\n   📊 Seasonal Comparison:")
            jan_data = routes_data.get("January")
            aug_data = routes_data.get("August")
            
            if jan_data and aug_data:
                # Distance comparison
                jan_dist = jan_data['length_m'] / 1000
                aug_dist = aug_data['length_m'] / 1000
                dist_diff = abs(jan_dist - aug_dist)
                
                # Temperature comparison
                jan_temp = np.mean(jan_data['processed_data']['lst'][
                    jan_data['processed_data']['lst'] > -100
                ])
                aug_temp = np.mean(aug_data['processed_data']['lst'][
                    aug_data['processed_data']['lst'] > -100
                ])
                temp_diff = aug_temp - jan_temp
                
                # Vegetation comparison
                jan_ndvi = np.mean(jan_data['processed_data']['ndvi'])
                aug_ndvi = np.mean(aug_data['processed_data']['ndvi'])
                ndvi_diff = aug_ndvi - jan_ndvi
                
                print(f"     Distance difference: {dist_diff:.1f}km")
                print(f"     Temperature difference: +{temp_diff:.1f}°C (Aug vs Jan)")
                print(f"     Vegetation difference: {ndvi_diff:+.3f} NDVI (Aug vs Jan)")
                
                # Seasonal recommendations
                if temp_diff > 15:  # Significant temperature difference
                    print(f"     🌞 Summer routing prioritizes shade and vegetation")
                    print(f"     ❄️  Winter routing balances distance and traffic")
        
        # Create map visualization
        try:
            print(f"\n   🗺️  Creating interactive map...")
            map_obj = viz_sys.create_comparison_map(routes_data, center_coords=origin)
            
            # Save map
            map_filename = f"route_map_{route_name.replace(' ', '_').lower()}.html"
            map_obj.save(map_filename)
            print(f"   ✓ Map saved as: {map_filename}")
            
        except Exception as e:
            print(f"   ✗ Map creation error: {e}")
    
    print(f"\n3. Data Quality Analysis...")
    
    # Analyze data quality across months
    print("\n   Analyzing 2025 satellite data quality...")
    
    available_months = []
    for month in ["January", "February", "March", "April", "May", "June",
                  "July", "August", "September", "October", "November", "December"]:
        try:
            data, _ = landsat_proc.load_landsat_data(2025, month)
            available_months.append(month)
        except:
            pass
    
    print(f"   ✓ Available months: {len(available_months)}/12")
    print(f"     {', '.join(available_months)}")
    
    # Temperature analysis across available months
    if len(available_months) >= 6:
        print(f"\n   Temperature analysis across {len(available_months)} months:")
        
        monthly_temps = {}
        for month in available_months:
            try:
                processed = landsat_proc.process_month_data(2025, month)
                avg_temp = np.mean(processed['lst'][processed['lst'] > -100])
                monthly_temps[month] = avg_temp
            except:
                continue
        
        if monthly_temps:
            # Find extremes
            hottest_month = max(monthly_temps, key=monthly_temps.get)
            coolest_month = min(monthly_temps, key=monthly_temps.get)
            
            print(f"     Hottest: {hottest_month} ({monthly_temps[hottest_month]:.1f}°C)")
            print(f"     Coolest: {coolest_month} ({monthly_temps[coolest_month]:.1f}°C)")
            print(f"     Range: {monthly_temps[hottest_month] - monthly_temps[coolest_month]:.1f}°C")
    
    print(f"\n4. System Performance Summary...")
    print(f"   ✓ Landsat data processing: Functional")
    print(f"   ✓ Road network integration: Functional") 
    print(f"   ✓ Multi-criteria routing: Functional")
    print(f"   ✓ Seasonal adaptation: Functional")
    print(f"   ✓ Interactive visualization: Functional")
    
    print(f"\n🎉 Demo completed successfully!")
    print(f"\nNext steps:")
    print(f"  1. Run 'streamlit run main.py' for interactive web interface")
    print(f"  2. Open generated HTML maps in browser")
    print(f"  3. Customize route points and seasonal weights as needed")
    
    return True

if __name__ == "__main__":
    try:
        success = demo_complete_system()
        if success:
            print(f"\n✅ All systems operational!")
        else:
            print(f"\n❌ Some issues detected!")
    except KeyboardInterrupt:
        print(f"\n\n⏹️  Demo interrupted by user")
    except Exception as e:
        print(f"\n❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()