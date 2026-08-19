import os
import math
import colorsys
import webbrowser
import requests
import plotly.graph_objects as go

API_KEY = ""
URL = "https://api.weather.yandex.ru/v2/forecast"

LAT_START, LAT_END = 56.17, 51.26
LON_START, LON_END = 23.17, 32.78
STEP_KM = 40


def get_color(temp):
    norm = max(0.0, min(1.0, (temp + 20) / 50))
    hue = (1.0 - norm) * (240 / 360)
    r, g, b = colorsys.hsv_to_rgb(hue, 0.85, 0.95)
    return f"#{int(r * 255):02x}{int(g * 255):02x}{int(b * 255):02x}"


def main():
    step_lat = STEP_KM / 111.0
    step_lon = STEP_KM / (111.0 * math.cos(math.radians(53.7)))

    lats, lons, labels, colors = [], [], [], []
    zone = 1

    headers = {"X-Yandex-Weather-Key": API_KEY}
    
    lat = LAT_START - step_lat / 2
    while lat > LAT_END:
        lon = LON_START + step_lon / 2
        while lon < LON_END:
            try:
                res = requests.get(
                    URL, 
                    params={"lat": lat, "lon": lon}, 
                    headers=headers, 
                    timeout=5
                )
                if res.status_code == 200:
                    temp = res.json()["fact"]["temp"]
                    lats.append(lat)
                    lons.append(lon)
                    labels.append(f"<b>Зона {zone}</b><br>{temp}°C")
                    colors.append(get_color(temp))
                    print(f"Загружена зона {zone}: {temp}°C")
                    zone += 1
            except Exception as e:
                print(f"Ошибка на координатах {lat:.2f}, {lon:.2f}: {e}")

            lon += step_lon
        lat -= step_lat

    fig = go.Figure(go.Scattermapbox(
        lat=lats,
        lon=lons,
        mode="markers+text",
        marker=dict(size=14, color=colors),
        text=labels,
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

    out_file = "weather_map.html"
    fig.write_html(out_file)
    webbrowser.open("file://" + os.path.realpath(out_file))


if __name__ == "__main__":
    main()