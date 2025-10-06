#!/usr/bin/env python3
"""
Abu Dhabi Smart Outdoor Activity Route Recommender
Sorbonne University Abu Dhabi Hackathon - Track A

This system integrates Landsat satellite data (2025) with OpenStreetMap road networks
to recommend optimal outdoor activity routes based on heat exposure, vegetation coverage,
and traffic conditions.

Author: Sorbonne Hackathon Team
Date: October 2025
"""

import numpy as np
import pandas as pd
import geopandas as gpd
import rasterio
from rasterio.transform import from_bounds
from rasterio.crs import CRS
import folium
import osmnx as ox
import networkx as nx
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from shapely.geometry import Point, LineString
import rasterstats
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

class LandsatProcessor:
    """Process Landsat data for Abu Dhabi urban analysis"""
    
    def __init__(self, dataset_path="dataset"):
        self.dataset_path = Path(dataset_path)
        self.metadata_path = self.dataset_path / "metadata"
        
        # Load metadata
        self.acquisition_dates = pd.read_csv(self.metadata_path / "acquisition_dates.csv")
        self.coordinates_grid = pd.read_csv(self.metadata_path / "coordinates_grid.csv")
        
        # Abu Dhabi bounding box (from coordinates_grid.csv)
        self.bounds = (54.3, 24.4, 54.5, 24.6)  # (west, south, east, north)
        
    def load_landsat_data(self, year=2025, month="January"):
        """Load Landsat .npy file for specific month"""
        # Find the file for the given year and month
        month_data = self.acquisition_dates[
            (self.acquisition_dates['year'] == year) & 
            (self.acquisition_dates['file_path'].str.contains(month))
        ]
        
        if month_data.empty:
            raise ValueError(f"No data found for {month} {year}")
        
        file_path = self.dataset_path / month_data.iloc[0]['file_path']
        
        # Load the numpy array (7, 743, 743)
        data = np.load(file_path)
        
        return data, file_path
    
    def create_geotiff_from_array(self, array, band_index, output_path):
        """Convert numpy array to GeoTIFF with proper coordinates"""
        
        # Extract single band
        band_data = array[band_index]
        
        # Define transform from bounds and array shape
        transform = from_bounds(
            self.bounds[0], self.bounds[1], self.bounds[2], self.bounds[3],
            band_data.shape[1], band_data.shape[0]
        )
        
        # Write GeoTIFF
        with rasterio.open(
            output_path,
            'w',
            driver='GTiff',
            height=band_data.shape[0],
            width=band_data.shape[1],
            count=1,
            dtype=band_data.dtype,
            crs='EPSG:4326',  # WGS84
            transform=transform,
        ) as dst:
            dst.write(band_data, 1)
        
        return output_path
    
    def calculate_ndvi(self, landsat_array):
        """Calculate NDVI from Landsat bands
        NDVI = (NIR - Red) / (NIR + Red)
        Band indices: Red=2 (Band 4), NIR=3 (Band 5)
        """
        red = landsat_array[2].astype(float)    # Band 4 (Red)
        nir = landsat_array[3].astype(float)    # Band 5 (NIR)
        
        # Avoid division by zero
        denominator = nir + red
        denominator[denominator == 0] = 0.0001
        
        ndvi = (nir - red) / denominator
        
        # Clip to valid NDVI range
        ndvi = np.clip(ndvi, -1, 1)
        
        return ndvi
    
    def calculate_ndbi(self, landsat_array):
        """Calculate NDBI (Normalized Difference Built-up Index)
        NDBI = (SWIR1 - NIR) / (SWIR1 + NIR)
        Band indices: NIR=3 (Band 5), SWIR1=4 (Band 6)
        """
        nir = landsat_array[3].astype(float)    # Band 5 (NIR)
        swir1 = landsat_array[4].astype(float)  # Band 6 (SWIR1)
        
        # Avoid division by zero
        denominator = swir1 + nir
        denominator[denominator == 0] = 0.0001
        
        ndbi = (swir1 - nir) / denominator
        
        # Clip to valid range
        ndbi = np.clip(ndbi, -1, 1)
        
        return ndbi
    
    def extract_lst(self, landsat_array):
        """Extract Land Surface Temperature from thermal band
        Band index: Thermal=6 (Band 10)
        Data is already in Kelvin, convert to Celsius
        """
        thermal_k = landsat_array[6].astype(float)  # Band 10 (Thermal)
        
        # Convert Kelvin to Celsius
        thermal_c = thermal_k - 273.15
        
        return thermal_c
    
    def identify_heat_islands(self, lst_array, threshold_percentile=75):
        """Identify urban heat island areas"""
        threshold = np.percentile(lst_array[lst_array > -100], threshold_percentile)
        heat_islands = lst_array > threshold
        
        # Calculate heat intensity (how much hotter than average)
        mean_temp = np.mean(lst_array[lst_array > -100])
        heat_intensity = np.maximum(0, lst_array - mean_temp)
        
        return heat_islands, heat_intensity
    
    def process_month_data(self, year=2025, month="January"):
        """Process all indices for a given month"""
        # Load raw data
        landsat_data, file_path = self.load_landsat_data(year, month)
        
        # Calculate indices
        ndvi = self.calculate_ndvi(landsat_data)
        ndbi = self.calculate_ndbi(landsat_data)
        lst = self.extract_lst(landsat_data)
        
        # Identify heat islands
        heat_islands, heat_intensity = self.identify_heat_islands(lst)
        
        results = {
            'ndvi': ndvi,
            'ndbi': ndbi,
            'lst': lst,
            'heat_islands': heat_islands,
            'heat_intensity': heat_intensity,
            'raw_data': landsat_data,
            'file_path': file_path
        }
        
        return results

class RouteOptimizer:
    """Route optimization using multiple criteria"""
    
    def __init__(self, landsat_processor):
        self.landsat_processor = landsat_processor
        self.road_graph = None
        
    def download_road_network(self, place_name="Abu Dhabi, United Arab Emirates"):
        """Download road network from OpenStreetMap"""
        try:
            # Download walking network (includes pedestrian paths)
            self.road_graph = ox.graph_from_place(
                place_name, 
                network_type='walk',
                which_result=1  # Get the first result
            )
            
            # Convert to undirected for route planning
            self.road_graph = ox.convert.to_undirected(self.road_graph)
            
            print(f"Downloaded road network: {len(self.road_graph.nodes)} nodes, {len(self.road_graph.edges)} edges")
            
        except Exception as e:
            print(f"Error downloading road network: {e}")
            # Create a simple test network if download fails
            self._create_test_network()
    
    def _create_test_network(self):
        """Create a simple test network for demonstration"""
        self.road_graph = nx.Graph()
        
        # Add some test nodes in Abu Dhabi area
        nodes = [
            (1, {'x': 54.35, 'y': 24.45}),
            (2, {'x': 54.37, 'y': 24.45}),
            (3, {'x': 54.39, 'y': 24.45}),
            (4, {'x': 54.35, 'y': 24.47}),
            (5, {'x': 54.37, 'y': 24.47}),
            (6, {'x': 54.39, 'y': 24.47}),
        ]
        
        self.road_graph.add_nodes_from(nodes)
        
        # Add edges with basic attributes
        edges = [
            (1, 2, {'length': 2000}), (2, 3, {'length': 2000}),
            (4, 5, {'length': 2000}), (5, 6, {'length': 2000}),
            (1, 4, {'length': 2200}), (2, 5, {'length': 2200}), (3, 6, {'length': 2200})
        ]
        
        self.road_graph.add_edges_from(edges)
    
    def extract_raster_to_roads(self, raster_array, attribute_name, buffer_distance=15):
        """Extract raster values to road segments using simple point sampling"""
        if self.road_graph is None:
            raise ValueError("Road network not loaded. Call download_road_network() first.")
        
        # Get bounds and pixel size from coordinates grid
        coords_grid = self.landsat_processor.coordinates_grid
        
        # Create mapping from lat/lon to pixel coordinates
        min_lat, max_lat = coords_grid['latitude'].min(), coords_grid['latitude'].max()
        min_lon, max_lon = coords_grid['longitude'].min(), coords_grid['longitude'].max()
        
        # Calculate pixel size
        lat_resolution = (max_lat - min_lat) / raster_array.shape[0]
        lon_resolution = (max_lon - min_lon) / raster_array.shape[1]
        
        # Add attributes to graph edges
        for u, v, key, data in self.road_graph.edges(keys=True, data=True):
            try:
                # Get node coordinates
                node_u = self.road_graph.nodes[u]
                node_v = self.road_graph.nodes[v]
                
                # Calculate midpoint of edge
                mid_lat = (node_u['y'] + node_v['y']) / 2
                mid_lon = (node_u['x'] + node_v['x']) / 2
                
                # Convert to pixel coordinates
                pixel_y = int((mid_lat - min_lat) / lat_resolution)
                pixel_x = int((mid_lon - min_lon) / lon_resolution)
                
                # Ensure within bounds
                pixel_y = max(0, min(pixel_y, raster_array.shape[0] - 1))
                pixel_x = max(0, min(pixel_x, raster_array.shape[1] - 1))
                
                # Extract value
                value = raster_array[pixel_y, pixel_x]
                
                # Normalize based on attribute type
                if attribute_name == 'thermal_cost':
                    # Higher temperature = higher cost (0-1 scale)
                    value = max(0, min(1, (value - 10) / 40))  # 10-50°C range
                elif attribute_name == 'vegetation_benefit':
                    # NDVI: normalize to 0-1 range
                    value = max(0, min(1, (value + 1) / 2))  # -1 to 1 -> 0 to 1
                
                data[attribute_name] = float(value)
                
            except Exception as e:
                # Use default value if sampling fails
                data[attribute_name] = 0.5
    
    def composite_cost_function(self, edge_data, weights):
        """Calculate composite cost for routing"""
        # Default values if attributes not present
        thermal_cost = edge_data.get('thermal_cost', 0.5)
        vegetation_benefit = edge_data.get('vegetation_benefit', 0.5)
        traffic_cost = edge_data.get('traffic_cost', 0.5)
        
        # Calculate weighted cost
        cost = (
            weights['thermal'] * thermal_cost +
            weights['vegetation'] * (1 - vegetation_benefit) +  # Higher vegetation = lower cost
            weights['traffic'] * traffic_cost
        )
        
        # Multiply by distance
        length = edge_data.get('length', 100)
        
        return max(cost * length, 0.001)  # Ensure positive cost
    
    def calculate_seasonal_route(self, origin_coords, dest_coords, month="January", year=2025):
        """Calculate optimal route for specific season"""
        if self.road_graph is None:
            self.download_road_network()
        
        print(f"Processing {month} {year} data...")
        
        # Process Landsat data for the month
        try:
            processed_data = self.landsat_processor.process_month_data(year, month)
            print("✓ Landsat data processed")
        except Exception as e:
            print(f"✗ Landsat processing error: {e}")
            return None
        
        # Extract data to roads
        try:
            print("Extracting thermal data to roads...")
            self.extract_raster_to_roads(processed_data['lst'], 'thermal_cost')
            print("✓ Thermal data extracted")
            
            print("Extracting vegetation data to roads...")
            self.extract_raster_to_roads(processed_data['ndvi'], 'vegetation_benefit')
            print("✓ Vegetation data extracted")
        except Exception as e:
            print(f"✗ Raster extraction error: {e}")
            return None
        
        # Add simple traffic cost (random for demo)
        try:
            print("Adding traffic costs...")
            edge_count = 0
            for u, v in self.road_graph.edges():
                # Get edge data (MultiGraph has multiple edges between nodes)
                edge_data = self.road_graph[u][v]
                
                # Handle MultiGraph case
                if isinstance(edge_data, dict):
                    # Single edge
                    road_type = edge_data.get('highway', 'residential')
                    # Handle case where highway is a list
                    if isinstance(road_type, list):
                        road_type = road_type[0] if road_type else 'residential'
                    
                    traffic_scores = {
                        'primary': 0.8, 'secondary': 0.6, 'tertiary': 0.4,
                        'residential': 0.2, 'footway': 0.1, 'path': 0.1
                    }
                    edge_data['traffic_cost'] = traffic_scores.get(road_type, 0.5)
                else:
                    # MultiGraph - multiple edges between same nodes
                    for key, data in edge_data.items():
                        road_type = data.get('highway', 'residential')
                        # Handle case where highway is a list
                        if isinstance(road_type, list):
                            road_type = road_type[0] if road_type else 'residential'
                        
                        traffic_scores = {
                            'primary': 0.8, 'secondary': 0.6, 'tertiary': 0.4,
                            'residential': 0.2, 'footway': 0.1, 'path': 0.1
                        }
                        data['traffic_cost'] = traffic_scores.get(road_type, 0.5)
                
                edge_count += 1
                if edge_count % 10000 == 0:
                    print(f"  Processed {edge_count} edges...")
            
            print(f"✓ Traffic costs added to {edge_count} edges")
        except Exception as e:
            print(f"✗ Traffic cost error: {e}")
            import traceback
            traceback.print_exc()
            return None
        
        # Seasonal weight adjustment
        if month in ['June', 'July', 'August', 'September']:  # Summer
            weights = {'thermal': 0.5, 'vegetation': 0.3, 'traffic': 0.2}
        else:  # Winter
            weights = {'thermal': 0.2, 'vegetation': 0.3, 'traffic': 0.5}
        
        # Find nearest nodes
        try:
            print(f"Finding nearest nodes for {origin_coords} -> {dest_coords}")
            origin_node = ox.nearest_nodes(
                self.road_graph, origin_coords[1], origin_coords[0]
            )
            dest_node = ox.nearest_nodes(
                self.road_graph, dest_coords[1], dest_coords[0]
            )
            
            print(f"Origin node: {origin_node}, Dest node: {dest_node}")
            
            # Ensure nodes are not lists (handle OSMnx output format)
            if isinstance(origin_node, list):
                origin_node = origin_node[0]
            if isinstance(dest_node, list):
                dest_node = dest_node[0]
            
            print(f"Final nodes: {origin_node} -> {dest_node}")
            
            # Calculate route using weighted Dijkstra
            def edge_weight(u, v, d):
                return self.composite_cost_function(d, weights)
            
            print("Calculating route...")
            route = nx.dijkstra_path(
                self.road_graph, origin_node, dest_node,
                weight=edge_weight
            )
            print(f"✓ Route calculated: {len(route)} nodes")
            
            # Get route coordinates
            route_coords = [(self.road_graph.nodes[node]['y'], self.road_graph.nodes[node]['x']) 
                           for node in route]
            
            # Calculate route statistics (use first edge key for MultiGraph)
            route_length = 0
            for i in range(len(route)-1):
                edge_data = self.road_graph[route[i]][route[i+1]]
                if isinstance(edge_data, dict):
                    # Regular graph
                    route_length += edge_data.get('length', 100)
                else:
                    # MultiGraph - get first edge
                    first_edge = list(edge_data.values())[0]
                    route_length += first_edge.get('length', 100)
            
            return {
                'route': route,
                'coordinates': route_coords,
                'length_m': route_length,
                'weights': weights,
                'processed_data': processed_data
            }
            
        except Exception as e:
            print(f"Route calculation error: {e}")
            import traceback
            traceback.print_exc()
            return None

class VisualizationSystem:
    """Create interactive visualizations"""
    
    def __init__(self, route_optimizer):
        self.route_optimizer = route_optimizer
    
    def create_comparison_map(self, routes_data, center_coords=(24.45, 54.37)):
        """Create map comparing different seasonal routes"""
        
        # Create base map
        m = folium.Map(
            location=center_coords,
            zoom_start=12,
            tiles='OpenStreetMap'
        )
        
        # Color scheme for different months
        colors = ['red', 'blue', 'green', 'orange', 'purple']
        
        for i, (month, route_data) in enumerate(routes_data.items()):
            if route_data and route_data['coordinates']:
                color = colors[i % len(colors)]
                
                # Add route line
                folium.PolyLine(
                    route_data['coordinates'],
                    color=color,
                    weight=5,
                    opacity=0.8,
                    popup=f"{month} Route - {route_data['length_m']:.0f}m"
                ).add_to(m)
                
                # Add start/end markers
                folium.Marker(
                    route_data['coordinates'][0],
                    popup=f"{month} - Start",
                    icon=folium.Icon(color=color, icon='play')
                ).add_to(m)
                
                folium.Marker(
                    route_data['coordinates'][-1],
                    popup=f"{month} - End",
                    icon=folium.Icon(color=color, icon='stop')
                ).add_to(m)
        
        return m
    
    def create_heatmap_overlay(self, processed_data, map_obj):
        """Add heatmap overlay to existing map"""
        
        try:
            from folium.plugins import HeatMap
        except ImportError:
            print("Warning: folium.plugins.HeatMap not available")
            return map_obj
        
        # Sample points from LST data for heatmap
        lst_data = processed_data['lst']
        coords_grid = self.route_optimizer.landsat_processor.coordinates_grid
        
        # Sample every 20th point to avoid overwhelming the map
        heat_data = []
        for idx in range(0, len(coords_grid), 20):
            row = coords_grid.iloc[idx]
            pixel_x, pixel_y = int(row['pixel_x']), int(row['pixel_y'])
            
            if pixel_x < lst_data.shape[1] and pixel_y < lst_data.shape[0]:
                temp = lst_data[pixel_y, pixel_x]
                if temp > -100:  # Valid temperature
                    heat_data.append([row['latitude'], row['longitude'], temp])
        
        # Add heatmap
        HeatMap(heat_data, radius=15, blur=10).add_to(map_obj)
        
        return map_obj

def main():
    """Main application logic"""
    st.set_page_config(
        page_title="Abu Dhabi Route Recommender",
        page_icon="🌡️",
        layout="wide"
    )
    
    st.title("🌡️ Smart Route Recommender for Abu Dhabi")
    st.markdown("*Optimizing outdoor activity routes based on heat, vegetation, and traffic*")
    
    # Initialize processors
    @st.cache_resource
    def init_system():
        landsat_proc = LandsatProcessor()
        route_opt = RouteOptimizer(landsat_proc)
        viz_sys = VisualizationSystem(route_opt)
        return landsat_proc, route_opt, viz_sys
    
    landsat_proc, route_opt, viz_sys = init_system()
    
    # Sidebar configuration
    st.sidebar.header("Route Configuration")
    
    # Predefined route pairs
    route_pairs = {
        "Corniche to Marina Mall": [(24.4539, 54.3773), (24.4648, 54.4669)],
        "Emirates Palace to Louvre": [(24.4620, 54.3188), (24.5335, 54.4019)],
        "Khalifa Park to Yas Island": [(24.4260, 54.3520), (24.4672, 54.6081)]
    }
    
    selected_pair = st.sidebar.selectbox(
        "Select Route Pair",
        list(route_pairs.keys())
    )
    
    origin, destination = route_pairs[selected_pair]
    
    # Month selection
    available_months = ["January", "February", "March", "April", "May", "June",
                       "July", "August", "September", "October", "November", "December"]
    
    comparison_mode = st.sidebar.radio(
        "Analysis Mode",
        ["Single Month", "Seasonal Comparison"]
    )
    
    if comparison_mode == "Single Month":
        selected_month = st.sidebar.selectbox("Select Month", available_months)
        months_to_analyze = [selected_month]
    else:
        months_to_analyze = st.sidebar.multiselect(
            "Select Months to Compare",
            available_months,
            default=["January", "August"]
        )
    
    # Calculate routes
    if st.sidebar.button("Calculate Routes"):
        with st.spinner("Calculating optimal routes..."):
            routes_data = {}
            
            for month in months_to_analyze:
                try:
                    route_data = route_opt.calculate_seasonal_route(
                        origin, destination, month, 2025
                    )
                    if route_data:
                        routes_data[month] = route_data
                except Exception as e:
                    st.error(f"Error calculating route for {month}: {e}")
            
            # Store in session state
            st.session_state.routes_data = routes_data
            st.session_state.selected_pair = selected_pair
    
    # Display results
    if hasattr(st.session_state, 'routes_data') and st.session_state.routes_data:
        routes_data = st.session_state.routes_data
        
        # Metrics display
        col1, col2, col3 = st.columns(3)
        
        if len(routes_data) > 0:
            first_route = list(routes_data.values())[0]
            
            with col1:
                st.metric(
                    "Route Distance",
                    f"{first_route['length_m']/1000:.1f} km"
                )
            
            with col2:
                avg_temp = np.mean(first_route['processed_data']['lst'])
                st.metric(
                    "Average Temperature",
                    f"{avg_temp:.1f}°C"
                )
            
            with col3:
                avg_ndvi = np.mean(first_route['processed_data']['ndvi'])
                st.metric(
                    "Vegetation Index",
                    f"{avg_ndvi:.2f}"
                )
        
        # Map visualization
        st.subheader("🗺️ Route Visualization")
        
        try:
            map_obj = viz_sys.create_comparison_map(routes_data)
            
            # Add heatmap if single month
            if len(routes_data) == 1:
                first_data = list(routes_data.values())[0]['processed_data']
                map_obj = viz_sys.create_heatmap_overlay(first_data, map_obj)
            
            # Display map
            st.components.v1.html(map_obj._repr_html_(), height=600)
            
        except Exception as e:
            st.error(f"Error creating map: {e}")
        
        # Analysis charts
        if len(routes_data) > 1:
            st.subheader("📊 Seasonal Comparison")
            
            # Create comparison dataframe
            comparison_data = []
            for month, route_data in routes_data.items():
                processed = route_data['processed_data']
                comparison_data.append({
                    'Month': month,
                    'Distance (km)': route_data['length_m'] / 1000,
                    'Avg Temperature (°C)': np.mean(processed['lst']),
                    'Avg NDVI': np.mean(processed['ndvi']),
                    'Heat Islands (%)': np.mean(processed['heat_islands']) * 100
                })
            
            df_comparison = pd.DataFrame(comparison_data)
            
            # Temperature comparison
            col1, col2 = st.columns(2)
            
            with col1:
                fig_temp = px.bar(
                    df_comparison, x='Month', y='Avg Temperature (°C)',
                    title="Average Temperature by Month",
                    color='Avg Temperature (°C)',
                    color_continuous_scale='Reds'
                )
                st.plotly_chart(fig_temp, use_container_width=True)
            
            with col2:
                fig_ndvi = px.bar(
                    df_comparison, x='Month', y='Avg NDVI',
                    title="Average Vegetation Index by Month",
                    color='Avg NDVI',
                    color_continuous_scale='Greens'
                )
                st.plotly_chart(fig_ndvi, use_container_width=True)
    
    # Information panel
    with st.expander("ℹ️ About this System"):
        st.markdown("""
        This system uses **Landsat satellite data from 2025** to recommend optimal outdoor activity routes in Abu Dhabi.
        
        **Data Sources:**
        - 🛰️ Landsat 8/9 imagery (7 spectral bands, 30m resolution)
        - 🗺️ OpenStreetMap road network
        - 🌡️ Land Surface Temperature (LST)
        - 🌿 Normalized Difference Vegetation Index (NDVI)
        - 🏢 Normalized Difference Built-up Index (NDBI)
        
        **Routing Algorithm:**
        - Weighted Dijkstra algorithm
        - Multi-criteria optimization (heat, vegetation, traffic)
        - Seasonal weight adjustment
        
        **Seasonal Adaptations:**
        - **Summer**: Prioritizes shade and vegetation (50% heat, 30% vegetation, 20% traffic)
        - **Winter**: Balances all factors (20% heat, 30% vegetation, 50% traffic)
        """)

if __name__ == "__main__":
    main()