# Weather-Aware Truck Routing System

A weather-aware truck routing system that helps drivers compare alternative road routes using weather conditions, truck load weight, estimated travel time, and weather risk levels.

## Project Overview

This project evaluates alternative truck routes and identifies a recommended route based on weather risk and travel time.

It combines a Python routing and weather analysis system with a Django backend and React frontend.

## Features

- Generate three alternative road route options.
- Retrieve road routes using OSRM.
- Retrieve weather information using OpenWeather.
- Analyze weather conditions at route checkpoints.
- Support checkpoint intervals of 10, 25, and 50 miles.
- Estimate arrival times at checkpoints.
- Classify weather risks as LOW, MODERATE, HIGH, SEVERE, and NO TRAVEL.
- Consider truck load weight when evaluating wind risk.
- Recommend a route based on weather risk and travel time.
- Display route options and checkpoints on an interactive map.
- View checkpoint weather conditions using a forecast time slider.

## Technology Stack

**Frontend**
- React
- JavaScript
- Leaflet
- React Leaflet
- Vite

**Backend**
- Python
- Django
- Django REST-style JSON API

**APIs and Libraries**
- OSRM
- OpenWeather API
- Folium
- Requests

## Project Structure

```text
weather-aware-truck-routing/
│
├── backend/
│   ├── backend/
│   ├── routing/
│   └── manage.py
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── MapView.jsx
│   │   └── App.css
│   └── package.json
│
├── src/
│   ├── main.py
│   ├── weather.py
│   ├── risk.py
│   ├── routing.py
│   └── route_checkpoints.py
│
├── requirements.txt
├── route_map.html
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/mlythia8-crypto/weather-aware-truck-routing.git
cd weather-aware-truck-routing
```

### 2. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure the OpenWeather API key

Obtain an API key from:

https://openweathermap.org/api

Set the environment variable in PowerShell:

```powershell
$env:OPENWEATHER_API_KEY="YOUR_API_KEY"
```

Replace `YOUR_API_KEY` with your actual API key.

Do not upload API keys or `.env` files to GitHub.

### 4. Start the Django backend

```powershell
cd backend
python manage.py runserver
```

Backend address:

```text
http://127.0.0.1:8000/
```

### 5. Start the React frontend

Open another terminal:

```powershell
cd frontend
npm install
npm.cmd run dev
```

Frontend address:

```text
http://localhost:5173/
```

## How to Use

1. Open the frontend application.
2. Enter the origin and destination coordinates.
3. Enter the truck load weight.
4. Select the departure date and time.
5. Choose a checkpoint interval.
6. Submit the route analysis.
7. Compare the alternative routes and their weather risks.
8. View the recommended route and checkpoint information on the map.
9. Use the forecast slider to explore available forecast conditions.

## Weather Risk Levels

| Risk Level | Description |
|---|---|
| LOW | Low weather risk |
| MODERATE | Moderate weather risk |
| HIGH | High weather risk |
| SEVERE | Severe weather risk |
| NO TRAVEL | Unsafe weather conditions according to the configured thresholds |

## Route Recommendation

The route recommendation considers:

1. Fewest SEVERE risk miles.
2. Fewest HIGH risk miles.
3. Lowest average weather risk