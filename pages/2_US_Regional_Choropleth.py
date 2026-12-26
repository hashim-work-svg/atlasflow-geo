import json
from pathlib import Path

import folium
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st
from streamlit_folium import st_folium

st.set_page_config(page_title="US Regional Choropleth — AtlasFlow", page_icon="🗺️", layout="wide")

st.markdown(
    """
    <style>
    .block-container { padding-top: 1.1rem; padding-bottom: 1rem; }
    [data-testid="stToolbar"], [data-testid="stDecoration"] { display: none; }
    </style>
    """,
    unsafe_allow_html=True,
)

GEO_PATH = Path(__file__).resolve().parent.parent / "data" / "us_states.geojson"
geo_data = json.loads(GEO_PATH.read_text(encoding="utf-8"))

rng = np.random.default_rng(2026)
rows = []
for feat in geo_data["features"]:
    name = feat["properties"].get("NAME", "Unknown")
    state_id = feat["properties"].get("STUSPS", name[:2].upper())
    ev_index = round(float(rng.uniform(38, 96)), 1)
    corridor_growth = round(float(rng.uniform(4.2, 29.8)), 1)
    active_fleets = int(rng.integers(420, 4800))
    rows.append({
        "id": state_id,
        "state": name,
        "ev_readiness_index": ev_index,
        "corridor_growth_pct": corridor_growth,
        "active_fleets": active_fleets,
    })
df_states = pd.DataFrame(rows)

with st.sidebar:
    st.markdown("### 🗺️ Choropleth Controls")
    metric_label = st.selectbox(
        "Spatial Metric",
        ["EV Readiness Index", "Corridor Growth (%)", "Active Telemetry Fleets"],
        index=0,
    )
    metric_map = {
        "EV Readiness Index": ("ev_readiness_index", "YlGnBu"),
        "Corridor Growth (%)": ("corridor_growth_pct", "PuBuGn"),
        "Active Telemetry Fleets": ("active_fleets", "BuGn"),
    }
    col_key, palette = metric_map[metric_label]

st.markdown(
    f"### US Regional Spatial Choropleth — <span style='color:#0D9488;'>{metric_label}</span>",
    unsafe_allow_html=True,
)
st.caption("Bundled GeoJSON polygon aggregation rendered with Folium Choropleth and top-state ranking.")

col_m, col_r = st.columns([1.6, 1.0], gap="medium")

with col_m:
    m = folium.Map(location=[39.5, -98.35], zoom_start=4, tiles="OpenStreetMap")
    folium.Choropleth(
        geo_data=geo_data,
        data=df_states,
        columns=["id", col_key],
        key_on="feature.properties.STUSPS",
        fill_color=palette,
        fill_opacity=0.82,
        line_opacity=0.35,
        legend_name=metric_label,
    ).add_to(m)
    st_folium(m, width=None, height=480, returned_objects=[])

with col_r:
    top12 = df_states.sort_values(col_key, ascending=False).head(12)
    fig = px.bar(
        top12.sort_values(col_key, ascending=True),
        x=col_key,
        y="state",
        orientation="h",
        color=col_key,
        color_continuous_scale="Teal",
        labels={col_key: metric_label, "state": ""},
    )
    fig.update_layout(
        height=480,
        margin=dict(l=8, r=12, t=12, b=10),
        coloraxis_showscale=False,
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(color="#0F172A", size=11),
    )
    st.plotly_chart(fig, width="stretch")
