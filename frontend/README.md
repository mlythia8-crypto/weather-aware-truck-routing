# Weather-Aware Truck Routing System

## Project Overview

The Weather-Aware Truck Routing System is a web-based application designed to help truck drivers identify safer routes by considering weather conditions, truck load weight, and estimated travel time.

The application generates alternative road routes, analyzes weather conditions at checkpoints, calculates weather risk levels, and recommends a suitable route.

## Key Features

- **Alternative Route Generation:** Generates three alternative road routes using OSRM.
- **Weather Forecast Integration:** Retrieves weather forecasts using the OpenWeather API.
- **Checkpoint-Based Analysis:** Analyzes weather conditions at configurable intervals of 10, 25, or 50 miles.
- **Weather Risk Classification:** Classifies weather conditions into Low, Moderate, High, Severe, and No Travel.
- **Load-Based Risk Assessment:** Considers truck load weight when evaluating wind-related risks.
- **Route Recommendation:** Compares route risk and travel time to recommend a suitable option.
- **Interactive Map:** Displays alternative routes and weather checkpoints.
- **Forecast Slider:** Allows users to explore forecast conditions at different hours after departure.
- **Weather Risk Visualization:** Uses colour-coded checkpoint markers to display risk levels.

## Technologies Used

### Frontend
- React.js
- Vite
- JavaScript
- React Leaflet
- Leaflet
- CSS

### Backend
- Python
- Django
- Django REST-style JSON endpoints

### APIs and Services
- OpenStreetMap
- OSRM Routing API
- OpenWeather API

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
│   │   ├── App.css
│   │   ├── MapView.jsx
│   │   └── index.css
│   └── package.json
│
├── src/
│   ├── main.py
│   ├── weather.py
│   ├── risk.py
│   ├── osrm_routing.py
│   ├── route_checkpoints.py
│   └── map_visualization.py
│
├── requirements.txt
├── README.md
└── route_map.html
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd weather-aware-truck-routing
```

### 2. Backend Setup

Install Python dependencies:

```bash
pip install -r requirements.txt
```

Configure your OpenWeather API key as an environment variable.

On Windows PowerShell:

```powershell
$env:OPENWEATHER_API_KEY="YOUR_API_KEY"
```

Start the Django backend:

```bash
cd backend
python manage.py migrate
python manage.py runserver
```

Backend URL:

```text
http://127.0.0.1:8000/
```

### 3. Frontend Setup

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend URL:

```text
http://localhost:5173/
```

## How to Use

1. Open the application in your browser.
2. Enter the origin and destination coordinates.
3. Enter the truck load weight.
4. Select a departure date and time.
5. Choose a checkpoint interval.
6. Click **Analyze Routes**.
7. View the three alternative routes.
8. Compare weather conditions and risk levels.
9. View the recommended route.
10. Use the forecast slider to explore weather conditions at different times.

## Weather Risk Levels

| Risk Level | Display Colour |
|---|---|
| Low | Green |
| Moderate | Yellow |
| High | Orange |
| Severe | Red |
| No Travel | Dark |

## Future Improvements

- Continuous weather heatmap visualization.
- Improved route optimization.
- Live traffic integration.
- More detailed weather forecasting.
- Cloud deployment and production monitoring.

## Project Status

The application currently supports alternative route generation, checkpoint-based weather analysis, risk classification, route recommendations, and interactive map visualization.

## License

This project was developed as part of a technical assessment.