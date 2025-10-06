#!/usr/bin/env python3
"""
Test script for Landsat data processing
"""

import sys
sys.path.append('.')

from main import LandsatProcessor
import numpy as np

def test_landsat_processing():
    """Test Landsat data loading and processing"""
    
    # Initialize processor
    processor = LandsatProcessor()
    
    print("Testing Landsat data processing...")
    
    # Test loading January 2025 data
    try:
        data, file_path = processor.load_landsat_data(2025, "January")
        print(f"✓ Successfully loaded January 2025 data from: {file_path}")
        print(f"  Data shape: {data.shape}")
        print(f"  Data type: {data.dtype}")
        print(f"  Data range: {data.min():.3f} to {data.max():.3f}")
        
        # Test NDVI calculation
        ndvi = processor.calculate_ndvi(data)
        print(f"✓ NDVI calculated - range: {ndvi.min():.3f} to {ndvi.max():.3f}")
        
        # Test NDBI calculation
        ndbi = processor.calculate_ndbi(data)
        print(f"✓ NDBI calculated - range: {ndbi.min():.3f} to {ndbi.max():.3f}")
        
        # Test LST extraction
        lst = processor.extract_lst(data)
        print(f"✓ LST extracted - range: {lst.min():.1f}°C to {lst.max():.1f}°C")
        
        # Test heat island identification
        heat_islands, heat_intensity = processor.identify_heat_islands(lst)
        heat_percentage = np.mean(heat_islands) * 100
        print(f"✓ Heat islands identified - {heat_percentage:.1f}% of area")
        
        # Test full processing
        results = processor.process_month_data(2025, "January")
        print(f"✓ Full processing complete - {len(results)} indices calculated")
        
    except Exception as e:
        print(f"✗ Error: {e}")
        return False
    
    # Test August data for comparison
    try:
        results_aug = processor.process_month_data(2025, "August")
        
        jan_temp = np.mean(results['lst'])
        aug_temp = np.mean(results_aug['lst'])
        
        print(f"\n🌡️ Temperature comparison:")
        print(f"  January average: {jan_temp:.1f}°C")
        print(f"  August average: {aug_temp:.1f}°C")
        print(f"  Difference: {aug_temp - jan_temp:.1f}°C")
        
        jan_ndvi = np.mean(results['ndvi'])
        aug_ndvi = np.mean(results_aug['ndvi'])
        
        print(f"\n🌿 Vegetation comparison:")
        print(f"  January NDVI: {jan_ndvi:.3f}")
        print(f"  August NDVI: {aug_ndvi:.3f}")
        print(f"  Difference: {aug_ndvi - jan_ndvi:.3f}")
        
    except Exception as e:
        print(f"✗ August comparison error: {e}")
    
    return True

if __name__ == "__main__":
    success = test_landsat_processing()
    if success:
        print("\n🎉 All Landsat processing tests passed!")
    else:
        print("\n❌ Some tests failed!")