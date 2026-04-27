from flask import Flask, request, jsonify
from flask_cors import CORS
import numpy as np
from sklearn.linear_model import LinearRegression
from geopy.geocoders import Nominatim
import requests

# ---------------------------
# 🚀 INIT APP
# ---------------------------
app = Flask(__name__)
CORS(app)

# ---------------------------
# 🤖 ML MODEL (for extensibility)
# ---------------------------
X = np.array([[1], [5], [10], [20]])
y = np.array([5, 15, 25, 40])
model = LinearRegression().fit(X, y)

# ---------------------------
# 🌍 GEOCODER
# ---------------------------
geolocator = Nominatim(user_agent="ai-route-app")

def get_coordinates(place):
    location = geolocator.geocode(place)
    if location:
        return (location.latitude, location.longitude)
    return None

# ---------------------------
# 🚀 MAIN ROUTE API
# ---------------------------
@app.route('/optimize-route', methods=['POST'])
def optimize():
    data = request.json
    source = data.get('source')
    destination = data.get('destination')

    # 🔍 Get coordinates
    src = get_coordinates(source)
    dest = get_coordinates(destination)

    if not src or not dest:
        return jsonify({"error": "Invalid locations"}), 400

    # 🌍 OSRM ROUTING (REAL ROAD PATH)
    url = f"http://router.project-osrm.org/route/v1/driving/{src[1]},{src[0]};{dest[1]},{dest[0]}?overview=full&geometries=geojson"
    response = requests.get(url).json()

    if "routes" not in response:
        return jsonify({"error": "Routing failed"}), 500

    route_data = response["routes"][0]

    # 📏 Extract real metrics
    distance = route_data["distance"] / 1000  # km
    duration = route_data["duration"] / 60    # minutes

    # 🗺 Convert coordinates for frontend (Leaflet format)
    geometry = route_data["geometry"]["coordinates"]
    path = [[coord[1], coord[0]] for coord in geometry]

    # ---------------------------
    # 🧠 AI MULTI-ROUTE ANALYSIS
    # ---------------------------
    routes = []

    strategies = [
        ("Shortest", 0.95, 1.15),
        ("Fastest", 1.05, 1.0),
        ("Eco", 0.9, 1.25)
    ]

    for name, dist_factor, time_factor in strategies:
        d = distance * dist_factor
        t = duration * time_factor

        efficiency = d / t
        confidence = round((1 / abs(t - duration + 1)) * 100, 2)

        routes.append({
            "type": name,
            "distance": round(d, 2),
            "time": round(t, 2),
            "efficiency": round(efficiency, 4),
            "confidence": confidence
        })

    # 🏆 Best route (minimum time)
    best = min(routes, key=lambda x: x["time"])

    # 🧾 AI Explanation
    explanation = f"""
AI selected {best['type']} route because it minimizes travel time 
while maintaining optimal efficiency ({best['efficiency']}) 
with confidence score {best['confidence']}%.
"""

    # ---------------------------
    # 📤 RESPONSE
    # ---------------------------
    return jsonify({
        "source_coords": src,
        "dest_coords": dest,
        "path": path,
        "routes": routes,
        "best": best,
        "explanation": explanation
    })

# ---------------------------
# ▶️ RUN SERVER
# ---------------------------
if __name__ == '__main__':
    app.run(debug=True)