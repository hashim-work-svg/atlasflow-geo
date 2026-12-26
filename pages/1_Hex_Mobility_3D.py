import pydeck as pdk
import plotly.express as px
import streamlit as st

from atlasflow_data import METROS, generate_mobility_points, get_hub_dataframe

st.set_page_config(page_title="3D Hex-Bin Corridor Analytics — AtlasFlow", page_icon="🔷", layout="wide")

st.markdown(
    """
    <style>
    .block-container { padding-top: 1.1rem; padding-bottom: 1rem; }
    [data-testid="stToolbar"], [data-testid="stDecoration"] { display: none; }
    </style>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.markdown("### 🔷 Hex-Bin 3D Controls")
    metro = st.selectbox("Metro Region", list(METROS.keys()), index=0)
    hex_radius = st.slider("Hex Bin Radius (m)", 120, 450, 220, step=20)
    elevation = st.slider("Elevation Scale", 2, 16, 7)

df_pts = generate_mobility_points(metro, n_points=1200, seed=99)
df_hubs = get_hub_dataframe(metro)
meta = METROS[metro]

st.markdown(
    f"### 3D Hex-Bin Spatial Aggregation — <span style='color:#0D9488;'>{metro}</span>",
    unsafe_allow_html=True,
)
st.caption("GPU-accelerated PyDeck HexagonLayer aggregating high-frequency urban mobility telemetry into 3D spatial bins.")

hex_layer = pdk.Layer(
    "HexagonLayer",
    data=df_pts,
    get_position="[lon, lat]",
    radius=hex_radius,
    elevation_scale=elevation,
    elevation_range=[0, 800],
    pickable=True,
    extruded=True,
    coverage=0.88,
    color_range=[
        [204, 251, 241],
        [94, 234, 212],
        [20, 184, 166],
        [13, 148, 136],
        [2, 132, 199],
        [245, 158, 11],
    ],
)

view = pdk.ViewState(
    latitude=meta["lat"],
    longitude=meta["lon"],
    zoom=11.4,
    pitch=48,
    bearing=-14,
)

st.pydeck_chart(
    pdk.Deck(
        layers=[hex_layer],
        initial_view_state=view,
        map_style=None,
        tooltip={"text": "Spatial Hex Bin\nElevation: {elevationValue} telemetry pings"},
    ),
    width="stretch",
    height=460,
)

c1, c2 = st.columns([1.2, 1.0])
with c1:
    st.dataframe(df_hubs, width="stretch", hide_index=True)
with c2:
    fig = px.pie(
        df_hubs,
        values="daily_trips",
        names="category",
        hole=0.52,
        color_discrete_sequence=["#0D9488", "#0284C7", "#7C3AED", "#EA580C"],
    )
    fig.update_layout(height=240, margin=dict(l=8, r=8, t=12, b=8))
    st.plotly_chart(fig, width="stretch")
