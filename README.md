# AtlasFlow Geospatial — Urban Mobility & Spatial Analytics Studio

An interactive geospatial analytics, urban mobility heatmap, 3D hex-bin aggregation, and regional GeoJSON choropleth studio built with **Python 3.13**, **Streamlit**, **Folium**, **PyDeck**, and **Plotly**—customized and deployed by **Muhammad Hashim** ([hashim.me.uk](https://hashim.me.uk/)).

![AtlasFlow Geospatial Mobility Heatmap](./screenshots/preview.png)

![AtlasFlow US Regional GeoJSON Choropleth](./screenshots/secondary.png)

## Highlights
- **Interactive Urban Mobility Heatmaps (`Home.py`):** Multi-metro telemetry switching (London, San Francisco, New York), adjustable kernel density heatmaps, hub overlay markers, and live Plotly corridor throughput & speed distributions.
- **3D Hex-Bin Aggregation (`1_Hex_Mobility_3D.py`):** PyDeck extruded `HexagonLayer` over Carto Positron basemaps with dynamic bin radius and elevation controls (zero Mapbox token required).
- **Regional GeoJSON Choropleth (`2_US_Regional_Choropleth.py`):** Polygon choropleth mapping powered by bundled `data/us_states.geojson` with metric selectors and live top-state ranking charts.
- **Pure-Python Lightweight Runtime:** Runs cleanly on Windows/Linux/macOS with zero GDAL/C compilation dependencies or external API keys.

## Local Development
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate | Unix: source .venv/bin/activate
pip install -r requirements.txt
streamlit run Home.py --server.port 4353
```

## License & Attribution
Customized from the MIT-licensed **[opengeos/streamlit-geospatial](https://github.com/opengeos/streamlit-geospatial)** open-source project by Qiusheng Wu. The original MIT `LICENSE` is preserved in full.
