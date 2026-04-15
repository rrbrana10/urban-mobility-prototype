# 🚦 Smart Mobility Intelligence System
### Real-Time Congestion Prediction & Safe Route Advisory for Urban Commuters

[![Status](https://img.shields.io/badge/status-active-00c9a7?style=flat-square)](.)
[![Stack](https://img.shields.io/badge/stack-Vanilla%20HTML%2FCSS%2FJS-6366f1?style=flat-square)](.)
[![IDE](https://img.shields.io/badge/IDE-Google%20Antigravity-f59e0b?style=flat-square)](.)
[![Single File](https://img.shields.io/badge/architecture-single--file-4caf82?style=flat-square)](.)

---

## 📋 Project Overview

The **Smart Mobility Intelligence System** is a fully self-contained, single-file (`index.html`) urban mobility prototype that solves a critical real-world problem: helping city commuters instantly identify the safest and fastest route through live congestion data.

Built with zero external dependencies or build tools, the entire application — HTML structure, CSS design system, and JavaScript simulation engine — lives in one file, making it an ideal candidate for rapid Agent-assisted iteration inside the **Google Antigravity IDE**.

### What the Agent Can Contribute

An Antigravity Agent is the perfect collaborator for this project. The codebase is:

- **Single-file**: The Agent operates on a single `index.html` — no module resolution, no build pipeline confusion, no dependency conflicts.
- **Simulation-heavy**: All data is generated client-side via JavaScript. Agents can extend datasets (zones, routes, alerts) without touching infrastructure.
- **Component-driven**: Each UI section (heatmap, route planner, SVG map, alerts, forecast) is rendered by a standalone JS function — perfect for Agent-scoped, isolated improvements.
- **Design-token-based**: All colors, spacing, and radii are controlled via CSS custom properties in `:root`, so the Agent can retheme the entire app with a single targeted edit.

---

## 🛰️ Mission Control Setup

### 1. Clone / Open in Antigravity

```bash
# Open the workspace in Antigravity IDE
# Set workspace root to:
c:\Users\<you>\OneDrive\Desktop\prompting\urban-mobility-prototype\
```

In **Antigravity Manager**, add this workspace:

| Field              | Value                                                                 |
|--------------------|-----------------------------------------------------------------------|
| **Workspace URI**  | `c:/Users/<you>/OneDrive/Desktop/prompting/urban-mobility-prototype` |
| **Corpus Name**    | `urban-mobility-prototype`                                            |
| **Primary File**   | `index.html`                                                          |
| **Language Mode**  | `HTML`                                                                |

### 2. Environment Variables & API Keys

This project requires **no API keys and no environment variables** by design. All data is simulated entirely in-browser using JavaScript.

> **Note for Agents:** If you extend this project to use real traffic APIs (e.g., Google Maps Platform, HERE Traffic, TomTom), add the following to your `.env` file at workspace root:

```env
# Optional — only needed when real API integration is added
GOOGLE_MAPS_API_KEY=your_key_here
HERE_TRAFFIC_API_KEY=your_key_here
TOMTOM_API_KEY=your_key_here
```

### 3. Running the Application

No build step, no `npm install`, no server required.

```bash
# Option A — Open directly in browser (Windows)
Start-Process "index.html"

# Option B — Serve locally with Python (optional, for fetch() calls if extended)
python -m http.server 8080
# Then visit: http://localhost:8080
```

---

## 🤖 Agent Implementation Plan

The following architectural goals are recommended as starting points for an Antigravity Agent's planning artifacts (`implementation_plan.md`).

### Goal 1 — Real Map Integration
Replace the current SVG schematic with an interactive tile map.

- **Suggested library**: Leaflet.js (CDN-injected, no npm required)
- **Agent tasks**: Inject Leaflet CSS/JS via `<link>` and `<script>` tags, replace `#city-map` SVG with a `<div id="leaflet-map">`, port `ZONE_COORDS` to `L.LatLng` objects, render zones as `L.circleMarker`, draw routes as `L.polyline`
- **Key constraint**: Remain single-file — inline all configuration

### Goal 2 — Real-Time API Feed
Swap simulated `generateZones()` with live traffic data.

- **Agent tasks**: Add `fetchLiveData()` async function, poll a traffic API every 30s using `setInterval`, map API response fields to the existing `zoneData` schema `{id, name, congestion, status}`, preserve all existing render functions unchanged

### Goal 3 — Persistent User Preferences
Save origin/destination history and theme preference.

- **Agent tasks**: Wrap `localStorage.setItem/getItem` in a `Prefs` module, persist last-used OD pair across refreshes, add a dark/light mode toggle with CSS class swap on `<body>`

### Goal 4 — Accessibility Pass
Bring the app to WCAG 2.1 AA compliance.

- **Agent tasks**: Audit all interactive elements for `aria-label`, add keyboard navigation to heatmap grid (`tabindex`, `role="grid"`), ensure color contrast ratios ≥ 4.5:1 for all status text, add a `prefers-reduced-motion` media query to disable `marchingAnts` animation

### Goal 5 — Mobile PWA Upgrade
Make the app installable as a Progressive Web App.

- **Agent tasks**: Add `manifest.json`, create `sw.js` service worker with cache-first strategy, add `<link rel="manifest">` and `<meta name="theme-color">` to `<head>`

---

## ⚙️ Terminal Execution Policy

Since this is a **zero-dependency, single-file project**, the risk profile of terminal commands is very low.

| Command Category         | Recommended Policy       | Rationale                                          |
|--------------------------|--------------------------|----------------------------------------------------|
| `Start-Process index.html` | **Always Proceed**      | Read-only browser launch, no side effects          |
| `python -m http.server`   | **Always Proceed**       | Local server, easily killed, no mutations          |
| File reads (`cat`, `type`) | **Always Proceed**      | Non-destructive                                    |
| File writes (Agent edits) | **Agent-Assisted**       | Review diffs before applying to avoid data loss    |
| `npm install` / `npx`     | **Require Approval**     | Not used in this project — flag if Agent proposes  |
| External API calls         | **Require Approval**     | Any `fetch()` to external services needs review    |

> **Recommended global setting for this workspace**: `Agent-Assisted` — approve file writes, auto-proceed on reads and local launches.

---

## 🧱 Tech Stack

| Layer            | Technology                          | Version / Notes                             |
|------------------|-------------------------------------|---------------------------------------------|
| **Structure**    | HTML5                               | Semantic, single-file, no framework         |
| **Styling**      | Vanilla CSS                         | CSS custom properties, CSS Grid, Flexbox    |
| **Logic**        | Vanilla JavaScript (ES2020)         | No transpilation, runs natively in browser  |
| **Typography**   | Google Fonts — Inter                | Loaded via CDN `<link>`                     |
| **Visualization**| Inline SVG                          | Schematic road network, 580×430 viewBox     |
| **Animations**   | CSS `@keyframes`                    | `marchingAnts` route path, `fadeSlideIn`   |
| **Data**         | Client-side simulation              | Randomized zone congestion, 25-node grid   |
| **AI Assistant** | Google Antigravity (Gemini 2.5 Pro) | Used for all planning, coding, and review  |
| **Build Tool**   | None                                | Zero build step — open and run             |
| **Package Mgr**  | None                                | Zero dependencies, no `node_modules`        |

---

## 🗂️ Project Structure

```
urban-mobility-prototype/
│
├── index.html          # ← Entire application (HTML + CSS + JS, ~1800 lines)
└── README.md           # ← This file
```

### Key Sections Inside `index.html`

| Lines (approx.) | Section                          |
|-----------------|----------------------------------|
| 1–11            | `<head>` — meta, fonts           |
| 12–900          | `<style>` — full design system   |
| 901–980         | `<body>` HTML — layout & panels  |
| 981–1050        | JS Constants (`ZONE_NAMES`, `OD_MAP`, `ZONE_COORDS`, etc.) |
| 1051–1100       | JS Data (`ROUTE_PATHS`, `TURN_DIRECTIONS`) |
| 1101–1140       | JS State & Utilities             |
| 1141–1220       | JS Data Generators               |
| 1221–1350       | JS Renderers (metrics, heatmap, map, routes, alerts, forecast) |
| 1351–1450       | JS Route Planner & Selectors     |
| 1451–1520       | JS Master Refresh & Boot (`init()`) |

---

## ✨ Features

- 🗺️ **SVG City Road Network** — 38 road segments, live congestion color overlay, animated route path
- 🔥 **25-Zone Heatmap** — clickable zones with congestion detail panel
- 🚗 **Multi-Modal Route Advisory** — Car, Bus, Metro+Auto, 2-Wheeler ranked by travel time
- 📋 **Turn-by-Turn Directions** — 30 pre-defined Bengaluru route sets with street names
- 📊 **4-Hour Forecast** — dynamic congestion trend bars
- 🚨 **Live Alerts** — rotating traffic incident ticker with 8 alerts
- ⏱️ **Real-Time Clock** — HH:MM:SS live feed
- 🔄 **Refresh Engine** — one-click full data regeneration with 600ms throttle

---

## 🤝 Contributing via Antigravity Agent

When assigning the Agent a task on this project:

1. **Be component-specific** — e.g., *"Update `renderHeatmap()` to animate zone cells on data refresh"* rather than *"improve the UI"*
2. **Reference function names directly** — all render functions are named predictably (`renderMap`, `renderTurnByTurn`, `computeAndRenderRoutes`, etc.)
3. **Leverage planning mode** for any change touching more than 2 functions — the Agent will output an `implementation_plan.md` for review before modifying code
4. **Prefer single-chunk edits** — the Agent uses `multi_replace_file_content` for precise, non-destructive edits

---

*Built with ❤️ using Google Antigravity — the agentic IDE for the modern web.*
