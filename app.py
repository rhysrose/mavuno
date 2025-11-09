import streamlit as st
import geemap.foliumap as geemap
import ee
import datetime

# Initialize the Earth Engine API
ee.Initialize()

# Streamlit page setup
st.set_page_config(page_title="AltitudeX Mavuno Prototype", layout="wide")

st.title("🌾 AltitudeX Mavuno – Satellite-based Farm Credit Prototype")

st.markdown("""
Use this prototype to visualize farm plots using satellite data.  
Select coordinates, view NDVI (vegetation index), and understand how the system could estimate farm productivity for financing.
""")

# Sidebar input section
st.sidebar.header("Farm Location Input")
lat = st.sidebar.number_input("Latitude", value=-6.8, format="%.6f")
lon = st.sidebar.number_input("Longitude", value=39.2, format="%.6f")

# Map creation
Map = geemap.Map(center=[lat, lon], zoom=10)
point = ee.Geometry.Point([lon, lat])

# NDVI computation (vegetation health)
collection = (
    ee.ImageCollection("COPERNICUS/S2_SR")
    .filterBounds(point)
    .filterDate("2024-01-01", datetime.date.today().isoformat())
    .filter(ee.Filter.lt("CLOUDY_PIXEL_PERCENTAGE", 20))
)

# Compute NDVI = (NIR - RED) / (NIR + RED)
def add_ndvi(image):
    ndvi = image.normalizedDifference(["B8", "B4"]).rename("NDVI")
    return image.addBands(ndvi)

ndvi_collection = collection.map(add_ndvi)
ndvi_median = ndvi_collection.select("NDVI").median()

# Add to map
Map.addLayer(ndvi_median, {"min": 0, "max": 1, "palette": ["brown", "yellow", "green"]}, "Median NDVI")
Map.addLayer(point, {"color": "red"}, "Farm Location")
#Map.add_colorbar_branca(colors=["brown", "yellow", "green"], vmin=0, vmax=1, caption="NDVI")
vis_params = {"min": 0, "max": 1, "palette": ["brown", "yellow", "green"]}
Map.add_colorbar_branca(vis_params, caption="NDVI")

Map.to_streamlit(height=600)

# Placeholder for credit score logic
st.sidebar.markdown("### Prototype Credit Score (demo)")
st.sidebar.success("Example Score: 72 / 100 (Moderate Productivity)")
