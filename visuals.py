# this code analyzes the flight data csv made in compiler.py, then maps the path

import pandas as pd
import numpy as np
import os

import json
import webbrowser
from pathlib import Path

print("Enter the date in numbers, to get flight data: ")
year = int(input("Year: "))
month = int(input("Month: "))
day = int(input("Day: "))

HEX = input("ENTER PLANE HEX CODE: ").lower()

path = f"data/{year}{month:02d}{day:02d}/{HEX}"
os.chdir(path)

CSV = f"{HEX}.csv"  # your file name

df = pd.read_csv(CSV)   # your file name
df["alt"] = pd.to_numeric(df["geom_alt_ft"], errors="coerce") * 0.3048   # metres
df = df.dropna(subset=["lat", "lon", "alt"])

# KML wants longitude first
coords = "\n".join(f"{r.lon},{r.lat},{r.alt}" for r in df.itertuples())

with open("route.kml", "w") as f:
    f.write(f"""<?xml version="1.0" encoding="UTF-8"?>
<kml xmlns="http://www.opengis.net/kml/2.2"><Placemark><name>Route</name>
<LineString><altitudeMode>absolute</altitudeMode>
<coordinates>{coords}</coordinates>
</LineString></Placemark></kml>""")

STEP_SIZE = 10      # points moved per arrow key press

df = pd.read_csv(CSV).dropna(subset=["lat", "lon"])

'''Longitude jumps from +180 to -180 at the antimeridian (in the Pacific),
which makes the flat map draw the line the long way around the world.
np.unwrap fixes this: if longitude changes by more than 180 degrees between
two points, it adds or subtracts 360 so the line takes the shorter way.'''

df["lon"] = np.degrees(np.unwrap(np.radians(df["lon"]))) 

points = df[["lat", "lon"]].values.tolist()
times = df["utc"].str[11:19].tolist()

html = """<!DOCTYPE html>
<meta charset="utf-8">
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<style>body{margin:0} #map{height:calc(100vh - 40px)}
#slider{display:block;width:96%;margin:10px auto;height:20px}
#clock{position:fixed;top:10px;right:10px;z-index:1000;background:#fff;color:#000;padding:8px}</style>
<div id="map"></div><div id="clock"></div>
<input type="range" id="slider" min="0" value="0">
<script>
const points = __POINTS__, times = __TIMES__;
const map = L.map("map");
L.tileLayer("https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}",
  {attribution: "Tiles &copy; Esri"}).addTo(map);
const route = L.polyline(points).addTo(map);
map.fitBounds(route.getBounds());
const dot = L.circleMarker(points[0], {radius: 7, color: "red", fillOpacity: 1}).addTo(map);
const slider = document.getElementById("slider");
slider.max = points.length - 1;

function show(i) {
  i = Math.max(0, Math.min(points.length - 1, i));  // stay within the route
  slider.value = i;
  dot.setLatLng(points[i]);
  document.getElementById("clock").textContent =
    times[i] + " UTC (point " + (i + 1) + " of " + points.length + ")";
}

slider.addEventListener("input", () => show(Number(slider.value)));

// capture the arrow keys before the map or slider can also react to them
window.addEventListener("keydown", (e) => {
  const direction = {ArrowRight: 1, ArrowLeft: -1}[e.key];
  if (!direction) return;
  e.preventDefault();
  e.stopPropagation();
  show(Number(slider.value) + direction * __STEP__);
}, true);

show(0);
</script>
"""

out = Path("animation.html")
out.write_text(html.replace("__POINTS__", json.dumps(points))
                   .replace("__TIMES__", json.dumps(times))
                   .replace("__STEP__", str(STEP_SIZE)), encoding="utf-8")
webbrowser.open(out.resolve().as_uri())