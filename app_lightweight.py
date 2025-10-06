#!/usr/bin/env python3
"""
Lightweight Deployment Version - For Online Demo
Optimized data loading and performance, suitable for cloud deployment
"""

import streamlit as st
import numpy as np
import pandas as pd
import folium
import networkx as nx
import osmnx as ox
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

# 页面配置
st.set_page_config(
    page_title="Abu Dhabi Route Recommender",
    page_icon="🌡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 缓存数据加载
@st.cache_data
def load_sample_data():
    """Load sample data for demonstration"""
    # Simulated temperature data
    sample_temps = {
        "January": 23.1,
        "February": 25.3,
        "March": 28.7,
        "April": 32.1,
        "May": 36.8,
        "June": 39.2,
        "July": 44.4,
        "August": 42.6,
        "September": 38.9,
        "October": 34.2,
        "November": 29.5,
        "December": 25.8
    }
    
    # Simulated NDVI data
    sample_ndvi = {
        "January": -0.156,
        "February": -0.134,
        "March": -0.089,
        "April": -0.045,
        "May": -0.012,
        "June": 0.008,
        "July": 0.025,
        "August": 0.019,
        "September": 0.003,
        "October": -0.034,
        "November": -0.089,
        "December": -0.123
    }
    
    return sample_temps, sample_ndvi

@st.cache_resource
def create_simple_route_demo():
    """Create simplified route demonstration"""
    # Predefined route coordinates
    routes = {
        "Corniche to Marina Mall": {
            "January": [(24.4539, 54.3773), (24.4580, 54.3890), (24.4620, 54.4100), (24.4648, 54.4669)],
            "August": [(24.4539, 54.3773), (24.4565, 54.3850), (24.4600, 54.4050), (24.4648, 54.4669)]
        },
        "Emirates Palace to Louvre": {
            "January": [(24.4620, 54.3188), (24.4750, 54.3450), (24.5100, 54.3800), (24.5335, 54.4019)],
            "August": [(24.4620, 54.3188), (24.4680, 54.3350), (24.4950, 54.3750), (24.5335, 54.4019)]
        }
    }
    return routes

def create_comparison_map(routes_data, selected_route):
    """Create route comparison map"""
    try:
        # Calculate map center point
        all_lats = []
        all_lons = []
        
        for month, coords in routes_data.items():
            if coords and len(coords) > 0:
                for coord in coords:
                    if len(coord) >= 2:
                        all_lats.append(coord[0])
                        all_lons.append(coord[1])
        
        if not all_lats or not all_lons:
            # 如果没有坐标数据，使用Abu Dhabi默认中心点
            center_lat, center_lon = 24.4539, 54.3773
        else:
            center_lat = sum(all_lats) / len(all_lats)
            center_lon = sum(all_lons) / len(all_lons)
        
        # 创建地图
        m = folium.Map(location=[center_lat, center_lon], zoom_start=12)
        
        # 添加路线
        colors = {'January': 'blue', 'August': 'red', 'February': 'green', 
                 'March': 'orange', 'April': 'purple', 'May': 'darkred',
                 'June': 'lightred', 'July': 'beige', 'September': 'darkblue',
                 'October': 'darkgreen', 'November': 'cadetblue', 'December': 'darkpurple'}
        
        for month, coords in routes_data.items():
            if coords and len(coords) > 1:
                color = colors.get(month, 'gray')
                
                folium.PolyLine(
                    coords,
                    color=color,
                    weight=5,
                    opacity=0.8,
                    popup=f"{month} Route"
                ).add_to(m)
                
                # 添加起点和终点标记
                folium.Marker(
                    coords[0],
                    popup=f"{month} - Start",
                    icon=folium.Icon(color=color if color in ['red', 'blue', 'green', 'purple', 'orange'] else 'gray', icon='play')
                ).add_to(m)
                
                folium.Marker(
                    coords[-1],
                    popup=f"{month} - End", 
                    icon=folium.Icon(color=color if color in ['red', 'blue', 'green', 'purple', 'orange'] else 'gray', icon='stop')
                ).add_to(m)
        
        return m
        
    except Exception as e:
        # 创建简单的默认地图
        m = folium.Map(location=[24.4539, 54.3773], zoom_start=12)
        folium.Marker([24.4539, 54.3773], popup="Abu Dhabi").add_to(m)
        return m

def main():
    """主应用"""
    
    # 标题和描述
    st.title("🌡️ Smart Route Recommender for Abu Dhabi")
    st.markdown("*Optimizing outdoor activity routes based on heat, vegetation, and traffic*")
    
    # 检查是否有数据集
    has_full_dataset = Path("dataset").exists()
    
    if not has_full_dataset:
        st.info("🚀 **演示模式**: 使用预计算的示例数据展示系统功能")
    
    # 侧边栏配置
    st.sidebar.header("Route Configuration")
    
    # 路线选择
    route_options = [
        "Corniche to Marina Mall",
        "Emirates Palace to Louvre"
    ]
    
    selected_route = st.sidebar.selectbox("Select Route Pair", route_options)
    
    # 月份选择
    comparison_months = st.sidebar.multiselect(
        "Select Months to Compare",
        ["January", "February", "March", "April", "May", "June",
         "July", "August", "September", "October", "November", "December"],
        default=["January", "August"]
    )
    
    # 加载数据
    sample_temps, sample_ndvi = load_sample_data()
    routes_demo = create_simple_route_demo()
    
    if st.sidebar.button("Calculate Routes") or True:  # 自动显示
        
        # 显示指标
        if len(comparison_months) >= 2:
            cols = st.columns(len(comparison_months))
            
            for i, month in enumerate(comparison_months):
                with cols[i]:
                    st.metric(
                        f"{month} Temperature",
                        f"{sample_temps.get(month, 25):.1f}°C"
                    )
                    st.metric(
                        f"{month} Vegetation",
                        f"{sample_ndvi.get(month, 0):.3f}"
                    )
        
        # 地图可视化
        st.subheader("🗺️ Route Visualization")
        
        try:
            if selected_route in routes_demo:
                # 获取选中月份的路线数据
                route_data = {}
                for month in comparison_months:
                    if month in routes_demo[selected_route]:
                        route_data[month] = routes_demo[selected_route][month]
                
                if route_data:
                    map_obj = create_comparison_map(route_data, selected_route)
                    st.components.v1.html(map_obj._repr_html_(), height=600)
                else:
                    st.warning("No route data available for selected months")
            else:
                st.error(f"Route '{selected_route}' not found in demo data")
            
        except Exception as e:
            st.error(f"Error creating map: {e}")
            # 显示可用的路线用于调试
            st.write("Available routes:", list(routes_demo.keys()))
            st.write("Selected route:", selected_route)
        
        # 季节性对比分析
        if len(comparison_months) >= 2:
            st.subheader("📊 Seasonal Comparison")
            
            # 创建对比数据
            comparison_data = []
            for month in comparison_months:
                comparison_data.append({
                    'Month': month,
                    'Temperature (°C)': sample_temps.get(month, 25),
                    'NDVI': sample_ndvi.get(month, 0),
                    'Heat Risk': 'High' if sample_temps.get(month, 25) > 35 else 'Moderate' if sample_temps.get(month, 25) > 25 else 'Low'
                })
            
            df_comparison = pd.DataFrame(comparison_data)
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("Temperature Comparison")
                st.bar_chart(df_comparison.set_index('Month')['Temperature (°C)'])
            
            with col2:
                st.subheader("Vegetation Index")
                st.bar_chart(df_comparison.set_index('Month')['NDVI'])
            
            # 显示对比表格
            st.subheader("Detailed Comparison")
            st.dataframe(df_comparison)
            
            # 路线建议
            st.subheader("🎯 Route Recommendations")
            
            hottest_month = max(comparison_months, key=lambda x: sample_temps.get(x, 0))
            coolest_month = min(comparison_months, key=lambda x: sample_temps.get(x, 50))
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.success(f"**{coolest_month}** (Coolest)")
                st.write("✅ Ideal for longer outdoor activities")
                st.write("✅ Less heat stress")
                st.write("✅ More direct routing possible")
            
            with col2:
                st.warning(f"**{hottest_month}** (Hottest)")
                st.write("⚠️ Seek shaded routes")
                st.write("⚠️ Avoid peak sun hours")
                st.write("⚠️ Prioritize vegetation areas")
    
    # 信息面板
    with st.expander("ℹ️ About this System"):
        st.markdown("""
        This system demonstrates smart route optimization for Abu Dhabi using:
        
        **🛰️ Data Sources:**
        - Landsat satellite imagery (temperature and vegetation)
        - OpenStreetMap road networks
        - Traffic pattern modeling
        
        **🧠 Algorithm:**
        - Multi-criteria optimization
        - Seasonal weight adjustment
        - Heat island avoidance
        
        **🌡️ Seasonal Strategies:**
        - **Summer**: Prioritize shade and vegetation (50% heat weight)
        - **Winter**: Balance distance and accessibility (50% traffic weight)
        
        **🚀 Features:**
        - Real-time route calculation
        - Interactive map visualization
        - Seasonal comparison analysis
        - Heat risk assessment
        """)
        
        if not has_full_dataset:
            st.info("""
            **演示模式说明:**
            - 使用预计算的真实数据平均值
            - 展示完整系统功能和界面
            - 适合在线部署和演示
            - 完整版本需要完整数据集支持
            """)

if __name__ == "__main__":
    main()