import React, { useEffect } from "react";

import {
  MapContainer,
  TileLayer,
  Polyline,
  CircleMarker,
  Popup,
  useMap,
} from "react-leaflet";

import "leaflet/dist/leaflet.css";

function FitRoutes({ routes }) {
  const map = useMap();

  useEffect(() => {
    const points = routes.flatMap((route) =>
      (route.coordinates || []).map(([lon, lat]) => [lat, lon])
    );

    if (points.length > 0) {
      map.fitBounds(points, { padding: [35, 35] });
    }
  }, [routes, map]);

  return null;
}

function getRiskColor(risk) {
  switch ((risk || "").toUpperCase()) {
    case "LOW":
      return "#16a34a";
    case "MODERATE":
      return "#eab308";
    case "HIGH":
      return "#f97316";
    case "SEVERE":
      return "#dc2626";
    case "NO TRAVEL":
      return "#111827";
    default:
      return "#64748b";
  }
}

function getCheckpointForecast(checkpoint, selectedHour) {
  const forecasts = checkpoint.forecast || [];

  if (forecasts.length === 0) {
    return null;
  }

  return forecasts.reduce((closest, current) => {
    const currentDifference = Math.abs(
      current.hours_from_departure - selectedHour
    );

    const closestDifference = Math.abs(
      closest.hours_from_departure - selectedHour
    );

    return currentDifference < closestDifference ? current : closest;
  });
}

function RouteLayer({
  route,
  color,
  recommendedRoute,
  selectedHour,
}) {
  const positions = (route.coordinates || []).map(
    ([lon, lat]) => [lat, lon]
  );

  return (
    <>
      <Polyline
        positions={positions}
        pathOptions={{
          color,
          weight: route.route_number === recommendedRoute ? 7 : 4,
          opacity: route.route_number === recommendedRoute ? 1 : 0.65,
        }}
      >
        <Popup>
          <strong>Route {route.route_number}</strong>
          <br />
          Via: {route.via}
          <br />
          Distance: {route.distance_km} km
          <br />
          Duration: {route.duration_minutes} minutes
          <br />
          Risk score: {route.risk_score}
        </Popup>
      </Polyline>

      {(route.checkpoints || []).map((checkpoint, index) => {
        const forecast = getCheckpointForecast(
          checkpoint,
          selectedHour
        );

        const risk =
          forecast?.overall_risk ||
          checkpoint.overall_risk ||
          "UNKNOWN";

        const riskColor = getRiskColor(risk);

        return (
          <React.Fragment key={`${route.route_number}-${index}`}>
            {/* Outer weather risk zone */}
            <CircleMarker
              center={[
                checkpoint.latitude,
                checkpoint.longitude,
              ]}
              radius={28}
              interactive={false}
              pathOptions={{
                color: riskColor,
                fillColor: riskColor,
                fillOpacity: 0.10,
                opacity: 0.25,
                weight: 1,
              }}
            />

            {/* Inner weather risk zone */}
            <CircleMarker
              center={[
                checkpoint.latitude,
                checkpoint.longitude,
              ]}
              radius={17}
              interactive={false}
              pathOptions={{
                color: riskColor,
                fillColor: riskColor,
                fillOpacity: 0.22,
                weight: 1,
              }}
            />

            {/* Checkpoint marker */}
            <CircleMarker
              center={[
                checkpoint.latitude,
                checkpoint.longitude,
              ]}
              radius={7}
              pathOptions={{
                color: "#ffffff",
                fillColor: riskColor,
                fillOpacity: 1,
                weight: 2,
              }}
            >
              <Popup>
                <strong>Route {route.route_number}</strong>
                <br />
                Checkpoint {index + 1}
                <br />
                Distance: {checkpoint.distance_from_start_miles} miles
                <br />
                Risk level: <strong>{risk}</strong>

                {forecast && (
                  <>
                    <br />
                    Forecast time: {forecast.forecast_time}
                    <br />
                    Weather: {forecast.weather_description}
                    <br />
                    Temperature: {forecast.temperature} °C
                    <br />
                    Wind: {forecast.wind_speed_mph} mph
                    <br />
                    Rain: {forecast.rain_inches_per_hour} in/hr
                  </>
                )}
              </Popup>
            </CircleMarker>
          </React.Fragment>
        );
      })}
    </>
  );
}

function MapView({
  routes = [],
  recommendedRoute,
  selectedHour = 0,
}) {
  const routeColors = ["#2563eb", "#f59e0b", "#9333ea"];

  const firstCoordinate = routes[0]?.coordinates?.[0];

  const center = firstCoordinate
    ? [firstCoordinate[1], firstCoordinate[0]]
    : [11.3, 77.5];

  return (
    <div className="map-section">
      <h2>Weather Risk Heatmap</h2>

      <p>
        Forecast time: {selectedHour.toFixed(1)} hours after departure
      </p>

      <div className="map-legend">
        {routes.map((route, index) => (
          <span key={route.route_number}>
            <i
              style={{
                background: routeColors[index % 3],
              }}
            />
            Route {route.route_number} — {route.via}
            {route.route_number === recommendedRoute
              ? " (Recommended)"
              : ""}
          </span>
        ))}
      </div>

      <div className="map-legend risk-legend">
        {[
          ["#16a34a", "Low"],
          ["#eab308", "Moderate"],
          ["#f97316", "High"],
          ["#dc2626", "Severe"],
          ["#111827", "No Travel"],
        ].map(([color, label]) => (
          <span key={label}>
            <i style={{ background: color }} />
            {label}
          </span>
        ))}
      </div>

      <MapContainer
        center={center}
        zoom={8}
        scrollWheelZoom={true}
        className="route-map"
      >
        <TileLayer
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />

        <FitRoutes routes={routes} />

        {routes.map((route, index) => (
          <RouteLayer
            key={route.route_number}
            route={route}
            color={routeColors[index % 3]}
            recommendedRoute={recommendedRoute}
            selectedHour={selectedHour}
          />
        ))}
      </MapContainer>
    </div>
  );
}

export default MapView;
