# Abu Dhabi Urban Evolution Dataset (2013-2025)

## Dataset Overview

This dataset contains **150 monthly Landsat satellite images** of Abu Dhabi city center, spanning from April 2013 to September 2025. The data is designed for analyzing urban growth, vegetation changes, and urban heat islands in one of the world's fastest-developing cities.

**Key Characteristics:**
- **Temporal Coverage:** April 2013 - September 2025
- **Spatial Coverage:** Abu Dhabi city center (54.3-54.5°E, 24.4-24.6°N)
- **Resolution:** 30 meters per pixel
- **Frequency:** One image per month (each 30days )
- **Total Images:** 150
- **Source:** Landsat 8/9 Surface Reflectance Collection 2

## Dataset Structure

```
dataset/
├── metadata/
│   ├── acquisition_dates.csv      # Inventory of all images
│   ├── coordinates_grid.csv       # Geographic reference grid
│   └── band_descriptions.json     # Technical documentation
├── 2013/
│   ├── April/
│   │   └── 20130415_B2_TO_B10.npy
│   ├── May/
│   │   └── 20130515_B2_TO_B10.npy
│   └── ...
├── 2014/
├── ...
└── 2025/
    └── September/
        └── 20250915_B2_TO_B10.npy
```

## Data Format

Each `.npy` file contains a **3D NumPy array** with shape `(7, height, width)`:
- **7 spectral bands** (index 0-6)
- **height × width:** 743 × 743 pixels

### Band Organization

| Index | Band Name | Wavelength | Resolution | Primary Use |
|-------|-----------|------------|------------|-------------|
| 0 | Blue (B2) | 0.45-0.51 μm | 30m | Soil/vegetation distinction |
| 1 | Green (B3) | 0.53-0.59 μm | 30m | Vegetation vigor |
| 2 | Red (B4) | 0.64-0.67 μm | 30m | Chlorophyll absorption |
| 3 | Near Infrared (B5) | 0.85-0.88 μm | 30m | Vegetation detection |
| 4 | SWIR 1 (B6) | 1.57-1.65 μm | 30m | Moisture content |
| 5 | SWIR 2 (B7) | 2.11-2.29 μm | 30m | Geology, minerals |
| 6 | Thermal (B10) | 10.6-11.19 μm | 100m→30m | Surface temperature |

**Important Notes:**
- Band 6: Temperature in Kelvin (convert to Celsius: `temperature_celsius = thermal - 273.15`)




## Metadata Files

### 1. acquisition_dates.csv

This file provides an inventory of all available images.

**Columns:**
- `date`: Acquisition date (YYYY-MM-DD format)
- `year`: Year of acquisition
- `file_path`: Relative path to the .npy file
- `matrix_shape`: Array dimensions (7, height, width)
- `data_min`: Minimum pixel value across all bands
- `data_max`: Maximum pixel value across all bands

### 2. coordinates_grid.csv
This file maps pixel positions to geographic coordinates.

**Columns:**
- `pixel_x`: Horizontal position in image (0 to width-1)
- `pixel_y`: Vertical position in image (0to height-1)
- `longitude`: East-West position in degrees 
- `latitude`: North-South position in degrees 
- `utm_y`: Northing in meters

Three coordinate systems are provided for different use cases:
- **Pixels:** For image processing (NumPy indexing)
- **Longitude/Latitude:** For mapping and GPS integration
- **UTM:** For precise distance calculations in meters


### 3. band_descriptions.json

Complete technical documentation of the dataset, including band specifications, and common indices formulas. Refer to this file for detailed information about data processing and interpretation.


## Technical Support

### Common Issues

**Issue:** NDVI values seem incorrect (e.g., water appears as vegetation)
Water surfaces can produce misleading NDVI values. Always mask water using NDWI before analyzing vegetation:
```python
water_mask = NDVI > 0.3
```
**Solution:** Apply water masking using NDWI before analysis.

**Issue:** RGB image appears too dark
**Solution:** Landsat surface reflectance values are typically 0-0.4. Multiply by 5 for visualization: `rgb * 5`

**Issue:** Unable to match pixels with GPS coordinates
**Solution:** The coordinate grid is sampled every 20 pixels. Interpolate for exact pixel locations.

## Additional Resources

- **Landsat Documentation:** https://www.usgs.gov/landsat-missions/landsat-surface-reflectance
- **NDVI Interpretation:** https://gisgeography.com/ndvi-normalized-difference-vegetation-index/
- **NDBI8 Interpretation:** https://pro.arcgis.com/fr/pro-app/3.3/arcpy/spatial-analyst/ndbi.htm
- **Google Earth Engine:** https://earthengine.google.com/
- **NumPy Documentation:** https://numpy.org/doc/

---