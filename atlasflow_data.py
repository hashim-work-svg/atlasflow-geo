import numpy as np
import pandas as pd


METROS = {
    "London Metro": {"lat": 51.5074, "lon": -0.1278, "zoom": 12, "hubs": [
        ("Canary Wharf Hub", 51.5054, -0.0235, "Logistics", 940),
        ("King's Cross Transit", 51.5308, -0.1238, "Transit", 1280),
        ("Shoreditch Micro-Hub", 51.5246, -0.0780, "Mobility", 870),
        ("Westminster Core", 51.4975, -0.1357, "Transit", 1120),
        ("Paddington Corridor", 51.5154, -0.1755, "EV Grid", 760),
        ("Southwark Bridge", 51.5045, -0.0865, "Mobility", 690),
        ("Stratford Interchange", 51.5416, -0.0033, "Logistics", 830),
        ("Camden Lock Station", 51.5413, -0.1463, "EV Grid", 610),
    ]},
    "San Francisco Bay": {"lat": 37.7749, "lon": -122.4194, "zoom": 12, "hubs": [
        ("SoMa Telemetry Hub", 37.7785, -122.3950, "Mobility", 1150),
        ("Embarcadero Terminal", 37.7955, -122.3937, "Transit", 1320),
        ("Mission Corridor", 37.7599, -122.4148, "EV Grid", 890),
        ("Financial District", 37.7946, -122.3999, "Logistics", 1040),
        ("Civic Center Plaza", 37.7793, -122.4193, "Transit", 920),
        ("Marina Green Dock", 37.8056, -122.4368, "Mobility", 670),
    ]},
    "New York Midtown": {"lat": 40.7549, "lon": -73.9840, "zoom": 12, "hubs": [
        ("Grand Central Node", 40.7527, -73.9772, "Transit", 1490),
        ("Hudson Yards Depot", 40.7536, -74.0018, "Logistics", 1180),
        ("SoHo Fleet Dock", 40.7233, -74.0030, "Mobility", 930),
        ("Midtown East Grid", 40.7580, -73.9685, "EV Grid", 840),
        ("Downtown FiDi Hub", 40.7075, -74.0113, "Transit", 1210),
        ("Brooklyn Dumbo Link", 40.7033, -73.9881, "Logistics", 780),
    ]},
}


def generate_mobility_points(metro_name: str = "London Metro", n_points: int = 900, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    meta = METROS[metro_name]
    hubs = meta["hubs"]
    rows = []
    per_hub = max(25, n_points // len(hubs))
    for hub_name, lat, lon, category, weight in hubs:
        lats = lat + rng.normal(0, 0.011, per_hub)
        lons = lon + rng.normal(0, 0.015, per_hub)
        speeds = np.clip(rng.normal(24.0, 7.5, per_hub), 6.0, 52.0)
        intensities = np.clip(rng.normal(weight / 1000.0, 0.22, per_hub), 0.15, 1.5)
        for la, lo, sp, inten in zip(lats, lons, speeds, intensities):
            rows.append({
                "hub": hub_name,
                "category": category,
                "lat": float(la),
                "lon": float(lo),
                "speed_kmh": round(float(sp), 1),
                "intensity": round(float(inten), 3),
            })
    return pd.DataFrame(rows)


def get_hub_dataframe(metro_name: str = "London Metro") -> pd.DataFrame:
    hubs = METROS[metro_name]["hubs"]
    return pd.DataFrame(hubs, columns=["hub", "lat", "lon", "category", "daily_trips"])
