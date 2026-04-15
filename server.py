"""
Smart Mobility Intelligence System — Flask API Server
======================================================
Endpoints:
  POST /api/refresh  → generate fresh zone dataset; returns {zones, metrics, alerts, forecast}
  GET  /api/zones    → current 25-zone congestion list
  GET  /api/metrics  → aggregate summary card values
  GET  /api/alerts   → n traffic alerts (default 3)
  GET  /api/forecast → 5-slot hour-by-hour congestion forecast
  GET  /api/routes   → ?origin=X&dest=Y  ranked transport modes
  GET  /             → serves index.html (static)
"""

import os
import random
import math
from datetime import datetime
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__, static_folder=".", static_url_path="")
CORS(app)

# ─── Static Data ─────────────────────────────────────────────────────────────

ZONE_NAMES = [
    "MG Road", "Koramangala", "Indiranagar", "Whitefield", "Electronic City",
    "Hebbal", "Yelahanka", "Jayanagar", "BTM Layout", "HSR Layout",
    "Marathahalli", "Sarjapur Rd", "Bannerghatta", "JP Nagar", "Rajajinagar",
    "Yeshwanthpur", "Peenya", "Majestic", "Shivajinagar", "KR Puram",
    "Old Airport", "Silk Board", "Hosur Rd", "Tumkur Rd", "Bellary Rd",
]

BASE_TIMES = {
    "Koramangala-Whitefield": 28,      "Koramangala-Electronic City": 20,
    "Koramangala-Hebbal": 32,          "Koramangala-Majestic": 18,
    "Koramangala-HSR Layout": 8,
    "Whitefield-MG Road": 30,          "Whitefield-Koramangala": 25,
    "Whitefield-Electronic City": 35,  "Whitefield-Silk Board": 30,
    "Whitefield-Indiranagar": 20,
    "Electronic City-Koramangala": 22, "Electronic City-Silk Board": 15,
    "Electronic City-Majestic": 38,    "Electronic City-Whitefield": 40,
    "Electronic City-BTM Layout": 18,
    "Hebbal-MG Road": 20,              "Hebbal-Whitefield": 45,
    "Hebbal-Peenya": 28,               "Hebbal-Majestic": 18,
    "Hebbal-KR Puram": 30,
    "Majestic-Koramangala": 22,        "Majestic-Electronic City": 38,
    "Majestic-Whitefield": 50,         "Majestic-Hebbal": 20,
    "Majestic-HSR Layout": 32,
    "Silk Board-Koramangala": 12,      "Silk Board-Electronic City": 18,
    "Silk Board-MG Road": 28,          "Silk Board-HSR Layout": 8,
    "Silk Board-BTM Layout": 10,
}

ROUTE_MODES = [
    {"name": "Car",          "icon": "🚗", "speed": 1.00, "delay": 1.20, "safe": "moderate"},
    {"name": "BMTC Bus",     "icon": "🚌", "speed": 1.35, "delay": 0.85, "safe": "safe"},
    {"name": "Metro + Auto", "icon": "🚇", "speed": 1.10, "delay": 0.38, "safe": "very-safe"},
    {"name": "2-Wheeler",    "icon": "🏍️", "speed": 0.80, "delay": 1.05, "safe": "caution"},
]

ALERT_POOL = [
    {"text": "Roadwork on Hosur Rd — Single lane open, expect 20-min delays",           "type": "warning",  "icon": "🚧"},
    {"text": "Heavy rain forecast near Silk Board — 2-wheelers advised to take shelter", "type": "caution",  "icon": "🌧️"},
    {"text": "Accident cleared at KR Puram junction — Traffic normalizing rapidly",      "type": "info",     "icon": "✅"},
    {"text": "VIP Movement: Outer Ring Rd closed 3–5 PM — use arterial alternates",     "type": "warning",  "icon": "🔒"},
    {"text": "Signal failure at MG Road junction — manual traffic control active",       "type": "critical", "icon": "⚠️"},
    {"text": "Emergency vehicle corridor active on Bellary Rd — Keep right",             "type": "caution",  "icon": "🚑"},
    {"text": "Metro construction: Whitefield corridor — 1 lane reduced until 9 PM",     "type": "warning",  "icon": "🏗️"},
    {"text": "Flash crowd at Majestic Bus Stand — avoid the 5–7 PM peak window",        "type": "info",     "icon": "⚡"},
]

STATUS_LABEL = {"free": "Free Flow", "moderate": "Moderate", "heavy": "Heavy", "gridlock": "Gridlock"}
CONG_COLOR   = {"free": "#4caf82", "moderate": "#f59e0b",   "heavy": "#f97316", "gridlock": "#ef4444"}

# ─── Server State (single dataset per refresh cycle) ─────────────────────────
_zone_data    = []
_alert_offset = 0

# ─── Pure utility functions ───────────────────────────────────────────────────

def rnd(lo: int, hi: int) -> int:
    return random.randint(lo, hi)

def to_status(pct: int) -> str:
    if pct < 30: return "free"
    if pct < 60: return "moderate"
    if pct < 80: return "heavy"
    return "gridlock"

def cong_color(pct: int) -> str:
    return CONG_COLOR[to_status(pct)]

def safety_chip(base: str, avg_cong: int) -> dict:
    if base == "very-safe": return {"label": "Very Safe", "color": "#00c9a7"}
    if base == "safe":
        return {"label": "Moderate", "color": "#f59e0b"} if avg_cong > 70 else {"label": "Safe", "color": "#4caf82"}
    if base == "moderate":
        return {"label": "Caution",  "color": "#f97316"} if avg_cong > 68 else {"label": "Moderate", "color": "#f59e0b"}
    if base == "caution":
        return {"label": "Risk",     "color": "#ef4444"} if avg_cong > 58 else {"label": "Caution", "color": "#f97316"}
    return {"label": "—", "color": "#7c84a3"}

def smart_time_label(h: int) -> str:
    ampm = "AM" if h < 12 else "PM"
    disp = 12 if h % 12 == 0 else h % 12
    return f"{disp}:00 {ampm}"

# ─── Data generators ─────────────────────────────────────────────────────────

def generate_zones() -> list:
    zones = []
    for i, name in enumerate(ZONE_NAMES):
        r = random.random()
        if   r < 0.28: congestion = rnd(5,  28)
        elif r < 0.60: congestion = rnd(30, 58)
        elif r < 0.83: congestion = rnd(60, 78)
        else:          congestion = rnd(80, 97)
        status = to_status(congestion)
        zones.append({
            "id":          i,
            "name":        name,
            "congestion":  congestion,
            "status":      status,
            "statusLabel": STATUS_LABEL[status],
            "color":       cong_color(congestion),
        })
    return zones

def _compute_metrics(zones: list) -> dict:
    if not zones:
        return {"avg": 0, "locked": 0, "free": 0, "delay": 0, "total": 0}
    total  = len(zones)
    avg    = round(sum(z["congestion"] for z in zones) / total)
    locked = sum(1 for z in zones if z["status"] == "gridlock")
    free   = sum(1 for z in zones if z["status"] == "free")
    delay  = max(0, round((avg - 20) / 10 * 4.5))
    return {"avg": avg, "locked": locked, "free": free, "delay": delay, "total": total}

def _build_forecast(base_avg: int) -> list:
    hour  = datetime.now().hour
    slots, val = [], base_avg
    for i in range(5):
        h = (hour + i) % 24
        if   7  <= h <= 10: drift = rnd(4,  10)
        elif 17 <= h <= 20: drift = rnd(6,  14)
        elif h >= 22 or h <= 5: drift = rnd(-10, -4)
        elif 11 <= h <= 16: drift = rnd(-2,  5)
        else:               drift = rnd(-4,  4)
        if i > 0:
            val = max(8, min(96, val + drift))
        slots.append({
            "label":     "Now" if i == 0 else f"+{i}h",
            "timeLabel": smart_time_label(h),
            "value":     round(val),
            "color":     cong_color(round(val)),
        })
    return slots

def _get_alerts(n: int = 3) -> list:
    return [ALERT_POOL[(_alert_offset + i) % len(ALERT_POOL)] for i in range(min(n, len(ALERT_POOL)))]

# ─── Boot: generate initial dataset ──────────────────────────────────────────
_zone_data = generate_zones()

# ─── Flask Routes ─────────────────────────────────────────────────────────────

@app.route("/")
def index():
    """Serve the frontend."""
    return send_from_directory(".", "index.html")

@app.route("/api/refresh", methods=["POST"])
def api_refresh():
    """Generate a fresh dataset and return all panel data in one response."""
    global _zone_data, _alert_offset
    _zone_data    = generate_zones()
    _alert_offset = (_alert_offset + 1) % len(ALERT_POOL)
    metrics       = _compute_metrics(_zone_data)
    return jsonify({
        "status":   "ok",
        "zones":    _zone_data,
        "metrics":  metrics,
        "alerts":   _get_alerts(3),
        "forecast": _build_forecast(metrics["avg"]),
    })

@app.route("/api/zones")
def api_zones():
    """Return current zone congestion data."""
    return jsonify(_zone_data)

@app.route("/api/metrics")
def api_metrics():
    """Return aggregate summary metrics."""
    return jsonify(_compute_metrics(_zone_data))

@app.route("/api/alerts")
def api_alerts():
    """Return n rotating traffic alerts with current timestamp."""
    n = min(int(request.args.get("n", 3)), len(ALERT_POOL))
    ts = datetime.now().strftime("%I:%M %p")
    return jsonify({"alerts": _get_alerts(n), "timestamp": ts})

@app.route("/api/forecast")
def api_forecast():
    """Return 5-slot hour-by-hour congestion forecast."""
    metrics = _compute_metrics(_zone_data)
    return jsonify(_build_forecast(metrics["avg"]))

@app.route("/api/routes")
def api_routes():
    """Return 4 transport modes ranked by estimated travel time for an OD pair."""
    origin = request.args.get("origin", "").strip()
    dest   = request.args.get("dest",   "").strip()
    if not origin or not dest:
        return jsonify({"error": "origin and dest query params are required"}), 400

    key       = f"{origin}-{dest}"
    base_time = BASE_TIMES.get(key, 30)

    # Sample 5 corridor zones to model congestion on the route
    sample   = random.sample(_zone_data, min(5, len(_zone_data))) if _zone_data else []
    avg_cong = round(sum(z["congestion"] for z in sample) / len(sample)) if sample else 50

    routes = []
    for mode in ROUTE_MODES:
        mult  = 1 + (avg_cong / 100) * mode["delay"]
        total = round(base_time * mode["speed"] * mult)
        delay = max(0, round(total - base_time * mode["speed"]))
        chip  = safety_chip(mode["safe"], avg_cong)
        routes.append({
            "name":        mode["name"],
            "icon":        mode["icon"],
            "total":       total,
            "delay":       delay,
            "avgCong":     avg_cong,
            "safetyLabel": chip["label"],
            "safetyColor": chip["color"],
        })

    routes.sort(key=lambda r: r["total"])
    return jsonify(routes)

# ─── Healthcheck ─────────────────────────────────────────────────────────────

@app.route("/api/health")
def api_health():
    return jsonify({"status": "ok", "zones": len(_zone_data)})

# ─── Entry point ─────────────────────────────────────────────────────────────

if __name__ == "__main__":
    host  = os.getenv("FLASK_HOST",  "0.0.0.0")
    port  = int(os.getenv("FLASK_PORT", 5000))
    debug = os.getenv("FLASK_DEBUG", "true").lower() == "true"
    print(f"\n🚦  Smart Mobility API  →  http://localhost:{port}")
    print(f"    Serving index.html from {os.path.abspath('.')}\n")
    app.run(host=host, port=port, debug=debug)
