import streamlit as st
import geemap
import ee
import datetime
import json
import os

# -----------------------------
# Earth Engine Initialization
# -----------------------------

# Use service account on Streamlit Cloud
if "earthengine" in st.secrets:
    ee_secrets = st.secrets["earthengine"]
    service_account = ee_secrets["service_account"]
    key_json = json.loads(ee_secrets["private_key"])
    credentials = ee.ServiceAccountCredentials.from_json_keyfile_dict(key_json)
    ee.Initialize(credentials)
else:
    # Local development: point to your JSON key path
    key_path = os.path.expanduser("~/mavuno/service_account.json")  # adjust if needed
    service_account = "mavuno-ee-access@mavunoapp.iam.gserviceaccount.com"
    credentials = ee.ServiceAccountCredentials(service_account, key_path)
    ee.Initialize(credentials)

# -----------------------------
# Streamlit Page Setup
# -----------------------------

st.set_page_config(page_title="AltitudeX Mavuno Prototype", layout="wide")
st.title("🌾 AltitudeX Mavuno – Satellite-based Farm Credit Prototype")
st.markdown("""
Visualize farm plots using satellite data.  
Select coordinates, view NDVI (vegetation index), and understand how farm productivity could be estimated for financing.
""")

# -----------------------------
# Sidebar Inputs
# -----------------------------

st.sidebar.header("Farm Location Input")
lat = st.sidebar.number_input("Latitude", value=-6.8, format="%.6f")
lon = st.sidebar.number_input("Longitude", value=39.2, format="%.6f")

# -----------------------------
# Map Creation
# -----------------------------

Map = geemap.Map(center=[lat, lon], zoom=10)
point = ee.Geometry.Point([lon, lat])

# Sentinel-2 image collection filter
collection = (
    ee.ImageCollection("COPERNICUS/S2_SR")
    .filterBounds(point)
    .filterDate("2024-01-01", datetime.date.today().isoformat())
    .filter(ee.Filter.lt("CLOUDY_PIXEL_PERCENTAGE", 20))
)

# NDVI computation
def add_ndvi(image):
    ndvi = image.normalizedDifference(["B8", "B4"]).rename("NDVI")
    return image.addBands(ndvi)

ndvi_collection = collection.map(add_ndvi)

if ndvi_collection.size().getInfo() == 0:
    st.warning("No Sentinel-2 imagery found for this location and date range.")
else:
    ndvi_median = ndvi_collection.select("NDVI").median()
    vis_params = {"min": 0, "max": 1, "palette": ["brown", "yellow", "green"]}
    Map.addLayer(ndvi_median, vis_params, "Median NDVI")
    Map.addLayer(point, {"color": "red"}, "Farm Location")
    Map.add_colorbar_branca(vis_params, caption="NDVI")

# Render map in Streamlit
Map.to_streamlit(height=600)

# -----------------------------
# Prototype Credit Score
# -----------------------------

st.sidebar.markdown("### Prototype Credit Score (demo)")
st.sidebar.success("Example Score: 72 / 100 (Moderate Productivity)")

