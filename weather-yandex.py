import os
import math
import colorsys
import webbrowser
from dataclasses import dataclass
import requests
from dotenv import load_dotenv
import plotly.graph_objects as go

load_dotenv()

API_KEY = os.getenv("YANDEX_WEATHER_KEY")
if not API_KEY:
    raise RuntimeError("YANDEX_WEATHER_KEY environment variable is not set")

URL = "https://api.weather.yandex.ru/v2/forecast"

LAT_START, LAT_END = 56.17, 51.26
LON_START, LON_END = 23.17, 32.78
STEP_KM = 40


@dataclass
class ZoneData:
    lat: float
    lon: float
    text: str
    color: str


def get_color(temp):
    norm = max(0.0, min(1.0, (temp + 20) / 50))
    hue = (1.0 - norm) * (240 / 360)
    r, g, b = colorsys.hsv_to_rgb(hue, 0.85, 0.95)
    return f"#{int(r * 255):02x}{int(g * 255):02x}{int(b * 255):02x}"


def main():
    step_lat = STEP_KM / 111.0
    step_lon = STEP_KM / (111.0 * math.cos(math.radians(53.7)))

    num_lats = math.ceil((LAT_START - step_lat / 2 - LAT_END) / step_lat)
    num_lons = math.ceil((LON_END - (LON_START + step_lon / 2)) / step_lon)

    zones = []
    zone_idx = 1
    headers = {"X-Yandex-Weather-Key": API_KEY}

    for i in range(num_lats):
        lat = (LAT_START - step_lat / 2) - i * step_lat
        for j in range(num_lons):
            lon = (LON_START + step_lon / 2) + j * step_lon

            try:
                res = requests.get(
                    URL,
                    params={"lat": lat, "lon": lon},
                    headers=headers,
                    timeout=5
                )
            except requests.RequestException as err:
                print(f"Request failed at {lat:.2f}, {lon:.2f}: {err}")
                continue

            if res.status_code == 200:
                temp = res.json()["fact"]["temp"]
                zones.append(
                    ZoneData(
                        lat=lat,
                        lon=lon,
                        text=f"<b>Зона {zone_idx}</b><br>{temp}°C",
                        color=get_color(temp)
                    )
                )
                print(f"Loaded zone {zone_idx}: {temp}°C")
                zone_idx += 1
            else:
                print(f"API status {res.status_code} at {lat:.2f}, {lon:.2f}")

    if not zones:
        print("No weather data fetched.")
        return

    fig = go.Figure(go.Scattermapbox(
        lat=[z.lat for z in zones],
        lon=[z.lon for z in zones],
        mode="markers+text",
        marker=dict(size=14, color=[z.color for z in zones]),
        text=[z.text for z in zones],
        textposition="top center"
    ))

    fig.update_layout(
        mapbox=dict(
            style="open-street-map",
            zoom=6,
            center=dict(lat=53.7, lon=27.9)
        ),
        margin=dict(r=0, t=30, l=0, b=0),
        title="Погода в Беларуси"
    )

    out_path = "weather_map.html"
    fig.write_html(out_path)
    webbrowser.open("file://" + os.path.realpath(out_path))


if __name__ == "__main__":
    main()
