import folium
from folium.plugins import HeatMap, MarkerCluster
import plotly.express as px
import streamlit as st
from streamlit_folium import st_folium

from atlasflow_data import METROS, generate_mobility_points, get_hub_dataframe

st.set_page_config(
    page_title="AtlasFlow Geospatial — Urban Mobility & Spatial Analytics",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .block-container { padding-top: 1.1rem; padding-bottom: 1rem; max-width: 100%; }
    [data-testid="stToolbar"], [data-testid="stDecoration"] { display: none; }
    [data-testid="stMetric"] {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 12px 16px;
        box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
    }
    .atlas-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding-bottom: 0.75rem;
        border-bottom: 1px solid #E2E8F0;
        margin-bottom: 1rem;
    }
    .atlas-badge {
        display: inline-block;
        background: #CCFBF1;
        color: #0F766E;
        font-size: 0.78rem;
        font-weight: 700;
        padding: 4px 10px;
        border-radius: 999px;
        letter-spacing: 0.02em;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.markdown("### 🌐 AtlasFlow Studio")
    st.caption("Urban Mobility, Hex-Bin Heatmaps & Spatial Analytics")
    metro = st.selectbox("Metro Telemetry Region", list(METROS.keys()), index=0)
    layer_mode = st.radio("Map Overlay Mode", ["Heatmap + Hubs", "Clustered Nodes", "Heatmap Only"], index=0)
    radius = st.slider("Heatmap Kernel Radius", min_value=10, max_value=32, value=18)
    st.divider()
    st.markdown(
        "**Architecture**\n"
        "- Folium + OpenStreetMap Tiles\n"
        "- PyDeck 3D Hex-Bin Aggregation\n"
        "- GeoJSON Choropleth Layers\n"
        "- Built by Muhammad Hashim"
    )

df_pts = generate_mobility_points(metro, n_points=960)
df_hubs = get_hub_dataframe(metro)
meta = METROS[metro]

st.markdown(
    f"""
    <div class="atlas-header">
        <div>
            <h2 style="margin:0;color:#0F172A;font-weight:800;letter-spacing:-0.02em;">
                AtlasFlow <span style="color:#0D9488;">Geospatial</span>
            </h2>
            <p style="margin:2px 0 0 0;color:#475569;font-size:0.92rem;">
                Real-Time Urban Mobility Telemetry, Corridor Density &amp; Spatial Hub Analytics — <b>{metro}</b>
            </p>
        </div>
        <span class="atlas-badge">SPATIAL ANALYTICS · PYTHON</span>
    </div>
    """,
    unsafe_allow_html=True,
)

k1, k2, k3, k4 = st.columns(4)
k1.metric("Active Telemetry Pings", f"{len(df_pts):,}", "+14.2%")
k2.metric("Monitored Metro Hubs", f"{len(df_hubs)}", "100% online")
k3.metric("Daily Corridor Trips", f"{int(df_hubs['daily_trips'].sum()):,}", "+8.7%")
k4.metric("Mean Corridor Speed", f"{df_pts['speed_kmh'].mean():.1f} km/h", "+1.4 km/h")

col_map, col_chart = st.columns([1.65, 1.0], gap="medium")

with col_map:
    st.markdown("#### Interactive Spatial Density & Mobility Hub Map")
    m = folium.Map(
        location=[meta["lat"], meta["lon"]],
        zoom_start=meta["zoom"],
        tiles="OpenStreetMap",
        control_scale=True,
    )

    if layer_mode in ("Heatmap + Hubs", "Heatmap Only"):
        heat_data = df_pts[["lat", "lon", "intensity"]].values.tolist()
        HeatMap(
            heat_data,
            radius=radius,
            blur=14,
            min_opacity=0.35,
            gradient={0.25: "#99F6E4", 0.55: "#0D9488", 0.8: "#0284C7", 1.0: "#F59E0B"},
            name="Mobility Density Heatmap",
        ).add_to(m)

    if layer_mode == "Clustered Nodes":
        cluster = MarkerCluster(name="Telemetry Clusters").add_to(m)
        for row in df_pts.head(220).itertuples():
            folium.CircleMarker(
                location=[row.lat, row.lon],
                radius=4,
                color="#0D9488",
                fill=True,
                fill_opacity=0.75,
                popup=f"{row.hub} ({row.speed_kmh} km/h)",
            ).add_to(cluster)

    if layer_mode in ("Heatmap + Hubs", "Clustered Nodes"):
        colors = {"Transit": "#0284C7", "Logistics": "#0D9488", "Mobility": "#7C3AED", "EV Grid": "#EA580C"}
        for row in df_hubs.itertuples():
            c = colors.get(row.category, "#0D9488")
            folium.CircleMarker(
                location=[row.lat, row.lon],
                radius=9,
                color="#FFFFFF",
                weight=2,
                fill=True,
                fill_color=c,
                fill_opacity=0.95,
                tooltip=f"{row.hub} · {row.category} · {row.daily_trips:,} trips/day",
            ).add_to(m)

    folium.LayerControl(collapsed=True).add_to(m)
    st_folium(m, width=None, height=455, returned_objects=[])

with col_chart:
    st.markdown("#### Corridor Throughput by Hub")
    fig = px.bar(
        df_hubs.sort_values("daily_trips", ascending=True),
        x="daily_trips",
        y="hub",
        color="category",
        orientation="h",
        color_discrete_map={
            "Transit": "#0284C7",
            "Logistics": "#0D9488",
            "Mobility": "#7C3AED",
            "EV Grid": "#EA580C",
        },
        labels={"daily_trips": "Daily Trips", "hub": "", "category": "Type"},
    )
    fig.update_layout(
        height=245,
        margin=dict(l=6, r=12, t=8, b=10),
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0, title=None),
        font=dict(color="#0F172A", size=11),
    )
    fig.update_xaxes(gridcolor="#F1F5F9")
    st.plotly_chart(fig, width="stretch")

    st.markdown("#### Speed Distribution by Sector")
    fig2 = px.box(
        df_pts,
        x="category",
        y="speed_kmh",
        color="category",
        color_discrete_map={
            "Transit": "#0284C7",
            "Logistics": "#0D9488",
            "Mobility": "#7C3AED",
            "EV Grid": "#EA580C",
        },
        labels={"category": "", "speed_kmh": "km/h"},
    )
    fig2.update_layout(
        height=175,
        margin=dict(l=6, r=12, t=6, b=6),
        showlegend=False,
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(color="#0F172A", size=11),
    )
    fig2.update_yaxes(gridcolor="#F1F5F9")
    st.plotly_chart(fig2, width="stretch")
