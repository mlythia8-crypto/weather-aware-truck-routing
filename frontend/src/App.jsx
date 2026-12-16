import React, { useState } from "react";
import "./App.css";
import MapView from "./MapView";
import "leaflet/dist/leaflet.css";

// Get current local date and time.
// Default departure time is 5 minutes ahead.
function getLocalDateTime() {
  const now = new Date();

  now.setMinutes(now.getMinutes() + 5);

  const local = new Date(
    now.getTime() - now.getTimezoneOffset() * 60000
  ).toISOString();

  return {
    date: local.slice(0, 10),
    time: local.slice(11, 16),
  };
}

function App() {
  const [formData, setFormData] = useState(() => {
    const current = getLocalDateTime();

    return {
      start_lat: "11.6643",
      start_lon: "78.1460",
      end_lat: "11.0168",
      end_lon: "76.9558",
      load_weight: "",
      interval_miles: "25",
      departure_date: current.date,
      departure_time: current.time,
    };
  });

  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [selectedForecastIndex, setSelectedForecastIndex] = useState(0);

  function handleChange(event) {
    const { name, value } = event.target;

    setFormData((previous) => ({
      ...previous,
      [name]: value,
    }));
  }

  async function handleSubmit(event) {
    event.preventDefault();

    setLoading(true);
    setError("");
    setResult(null);
    setSelectedForecastIndex(0);

    try {
      // Validate truck load weight first.
      const loadWeight = Number(formData.load_weight);

      if (
        formData.load_weight.trim() === "" ||
        !Number.isFinite(loadWeight) ||
        loadWeight <= 0
      ) {
        throw new Error(
          "Truck load weight must be greater than zero."
        );
      }

      // Build the local departure date and time.
      const departureDateTime =
        `${formData.departure_date}T${formData.departure_time}:00`;

      const selectedDate = new Date(departureDateTime);
      const now = new Date();

      if (Number.isNaN(selectedDate.getTime())) {
        throw new Error("Please enter a valid departure date and time.");
      }

      if (selectedDate.getTime() < now.getTime()) {
        throw new Error(
          "Please select a future departure date and time."
        );
      }

      // Validate checkpoint interval.
      const intervalMiles = Number(formData.interval_miles);

      if (![10, 25, 50].includes(intervalMiles)) {
        throw new Error(
          "Checkpoint interval must be 10, 25, or 50 miles."
        );
      }

      // Send journey details to Django backend.
     const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

const response = await fetch(
  `${API_URL}/api/analyze/`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            start_lat: Number(formData.start_lat),
            start_lon: Number(formData.start_lon),
            end_lat: Number(formData.end_lat),
            end_lon: Number(formData.end_lon),
            load_weight: loadWeight,
            interval_miles: intervalMiles,
            departure_time: departureDateTime,
          }),
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || "Unable to analyze routes.");
      }

      setResult(data);

    } catch (err) {
      setError(err.message);

    } finally {
      setLoading(false);
    }
  }

  const recommendedRoute = result?.routes?.find(
    (route) => route.route_number === result.recommended_route
  );

  // Collect forecast records from the recommended route.
  const forecastTimeline = [
    ...new Map(
      (recommendedRoute?.checkpoints || [])
        .flatMap((checkpoint) => checkpoint.forecast || [])
        .map((forecast) => [forecast.forecast_time, forecast])
    ).values(),
  ].sort(
    (a, b) =>
      a.hours_from_departure - b.hours_from_departure
  );

  const selectedForecast = forecastTimeline[selectedForecastIndex];

  function getRiskLabel(score) {
    if (score == null) return "Not Available";
    if (score <= 1) return "Low";
    if (score <= 2) return "Moderate";
    if (score <= 3) return "High";
    if (score <= 4) return "Severe";
    return "No Travel";
  }

  function getRiskStyle(risk) {
    const styles = {
      LOW: { background: "#dcfce7", color: "#166534" },
      MODERATE: { background: "#fef9c3", color: "#854d0e" },
      HIGH: { background: "#ffedd5", color: "#9a3412" },
      SEVERE: { background: "#fee2e2", color: "#991b1b" },
      "NO TRAVEL": { background: "#e5e7eb", color: "#111827" },
    };

    return styles[risk] || {
      background: "#f1f5f9",
      color: "#475569",
    };
  }

  function getNearestForecast(checkpoint, selectedHour) {
    const forecasts = checkpoint.forecast || [];

    if (forecasts.length === 0) return null;

    return forecasts.reduce((nearest, current) => {
      const currentDifference = Math.abs(
        current.hours_from_departure - selectedHour
      );

      const nearestDifference = Math.abs(
        nearest.hours_from_departure - selectedHour
      );

      return currentDifference < nearestDifference
        ? current
        : nearest;
    });
  }

  function formatForecastTime(value) {
    if (!value) return "Time unavailable";
    return value.replace("T", " ");
  }

  const currentDateTime = getLocalDateTime();

  return (
    <div className="app">
      <header className="header">
        <div>
          <h1>Weather-Aware Truck Routing</h1>
          <p>Smarter routes. Safer journeys.</p>
        </div>

        <span className="status">● System Ready</span>
      </header>

      <main className="container">
        <section className="intro">
          <h2>Plan Your Journey</h2>

          <p>
            Analyze road routes using weather conditions,
            truck load weight and estimated travel time.
          </p>
        </section>

        <section className="panel">
          <h2>Journey Details</h2>

          <form onSubmit={handleSubmit}>
            <div className="form-grid">
              <label>
                Starting Latitude
                <input
                  name="start_lat"
                  type="number"
                  step="any"
                  value={formData.start_lat}
                  onChange={handleChange}
                  required
                />
              </label>

              <label>
                Starting Longitude
                <input
                  name="start_lon"
                  type="number"
                  step="any"
                  value={formData.start_lon}
                  onChange={handleChange}
                  required
                />
              </label>

              <label>
                Destination Latitude
                <input
                  name="end_lat"
                  type="number"
                  step="any"
                  value={formData.end_lat}
                  onChange={handleChange}
                  required
                />
              </label>

              <label>
                Destination Longitude
                <input
                  name="end_lon"
                  type="number"
                  step="any"
                  value={formData.end_lon}
                  onChange={handleChange}
                  required
                />
              </label>

              <label>
                Truck Load Weight (lbs)
                <input
                  name="load_weight"
                  type="number"
                  value={formData.load_weight}
                  onChange={handleChange}
                  required
                />
              </label>

              <label>
                Weather Checkpoint Interval
                <select
                  name="interval_miles"
                  value={formData.interval_miles}
                  onChange={handleChange}
                >
                  <option value="10">Every 10 miles</option>
                  <option value="25">Every 25 miles</option>
                  <option value="50">Every 50 miles</option>
                </select>
              </label>

              <label>
                Departure Date
                <input
                  name="departure_date"
                  type="date"
                  min={currentDateTime.date}
                  value={formData.departure_date}
                  onChange={handleChange}
                  required
                />
              </label>

              <label>
                Departure Time
                <input
                  name="departure_time"
                  type="time"
                  min={
                    formData.departure_date === currentDateTime.date
                      ? currentDateTime.time
                      : undefined
                  }
                  value={formData.departure_time}
                  onChange={handleChange}
                  required
                />
              </label>
            </div>

            <button type="submit" disabled={loading}>
              {loading ? "Analyzing Routes..." : "Analyze Safe Routes"}
            </button>
          </form>
        </section>

        {error && <div className="error">{error}</div>}

        {result && (
          <section className="results">
            <h2>Route Analysis Results</h2>

            {recommendedRoute && (
              <div className="recommendation">
                <h3>
                  Recommended Route: {recommendedRoute.route_number}
                </h3>

                <p>
                  Via <strong>{recommendedRoute.via}</strong>
                </p>

                <div className="recommendation-details">
                  <div>
                    <span>Distance</span>
                    <strong>{recommendedRoute.distance_km} km</strong>
                  </div>

                  <div>
                    <span>Travel Time</span>
                    <strong>
                      {recommendedRoute.duration_minutes} minutes
                    </strong>
                  </div>

                  <div>
                    <span>Weather Risk</span>
                    <strong>
                      {getRiskLabel(recommendedRoute.risk_score)}
                    </strong>
                  </div>

                  <div>
                    <span>Weather Coverage</span>
                    <strong>
                      {recommendedRoute.coverage_percentage}%
                    </strong>
                  </div>
                </div>

                <p className="recommendation-reason">
                  {result.recommendation_type === "WEATHER-BASED"
                    ? "Selected using weather risk and travel time comparison."
                    : "This is a provisional recommendation because weather data coverage is incomplete."}
                </p>
              </div>
            )}

            {/* 48-hour forecast slider */}
            <section className="forecast-section">
              <h2>48-Hour Weather Forecast</h2>

              {forecastTimeline.length > 0 && selectedForecast ? (
                <>
                  <p>
                    Recommended route: Route {recommendedRoute.route_number}
                    {" — "}
                    Via {recommendedRoute.via}
                  </p>

                  <div className="forecast-slider-container">
                    <label>
                      Forecast time:{" "}
                      <strong>
                        {formatForecastTime(
                          selectedForecast.forecast_time
                        )}
                      </strong>
                    </label>

                    <input
                      type="range"
                      min="0"
                      max={forecastTimeline.length - 1}
                      step="1"
                      value={selectedForecastIndex}
                      onChange={(event) =>
                        setSelectedForecastIndex(
                          Number(event.target.value)
                        )
                      }
                      className="forecast-slider"
                    />

                    <div className="forecast-slider-labels">
                      <span>
                        {formatForecastTime(
                          forecastTimeline[0].forecast_time
                        )}
                      </span>

                      <span>
                        {formatForecastTime(
                          forecastTimeline[
                            forecastTimeline.length - 1
                          ].forecast_time
                        )}
                      </span>
                    </div>

                    <p>
                      Hours from departure:{" "}
                      {selectedForecast.hours_from_departure}
                    </p>
                  </div>

                  <h3>Weather at Route Checkpoints</h3>

                  <div className="forecast-grid">
                    {recommendedRoute.checkpoints.map(
                      (checkpoint, index) => {
                        const forecast = getNearestForecast(
                          checkpoint,
                          selectedForecast.hours_from_departure
                        );

                        if (!forecast) return null;

                        return (
                          <article
                            className="forecast-card"
                            key={index}
                          >
                            <h4>Checkpoint {index + 1}</h4>

                            <p>
                              Distance: {checkpoint.distance_km} km
                            </p>

                            <p>
                              Forecast:{" "}
                              {formatForecastTime(
                                forecast.forecast_time
                              )}
                            </p>

                            <p>
                              Weather: {forecast.weather_description}
                            </p>

                            <p>
                              Temperature: {forecast.temperature ?? "N/A"} °C
                            </p>

                            <p>
                              Wind: {forecast.wind_speed_mph} mph
                            </p>

                            <p>
                              Rain: {forecast.rain_inches_per_hour} in/hr
                            </p>

                            <p>
                              Snow: {forecast.snow_inches_per_hour} in/hr
                            </p>

                            <div className="forecast-risks">
                              {[
                                ["Wind", forecast.wind_risk],
                                ["Rain", forecast.rain_risk],
                                ["Snow", forecast.snow_risk],
                                ["Overall", forecast.overall_risk],
                              ].map(([label, risk]) => (
                                <div key={label}>
                                  <span>{label}</span>

                                  <strong
                                    style={{
                                      ...getRiskStyle(risk),
                                      padding: "5px 9px",
                                      borderRadius: "6px",
                                      display: "inline-block",
                                    }}
                                  >
                                    {risk}
                                  </strong>
                                </div>
                              ))}
                            </div>
                          </article>
                        );
                      }
                    )}
                  </div>
                </>
              ) : (
                <p>
                  No 48-hour forecast records are available for this route.
                </p>
              )}
            </section>

            {/* Dynamic weather heatmap */}
            <MapView
              routes={result.routes}
              recommendedRoute={result.recommended_route}
              selectedHour={selectedForecast?.hours_from_departure ?? 0}
            />

            <h2 className="comparison-heading">
              Compare Alternative Routes
            </h2>

            <div className="route-grid">
              {result.routes.map((route) => (
                <article
                  className={`route-card ${
                    route.route_number === result.recommended_route
                      ? "best-route"
                      : ""
                  }`}
                  key={route.route_number}
                >
                  <h3>Route {route.route_number}</h3>

                  <p>Via: {route.via}</p>

                  <p>Distance: {route.distance_km} km</p>

                  <p>
                    Travel Time: {route.duration_minutes} minutes
                  </p>

                  <p>
                    Risk Score: {route.risk_score} (
                    {getRiskLabel(route.risk_score)})
                  </p>

                  <p>
                    Weather Coverage: {route.coverage_percentage}%
                  </p>

                  <p>Checkpoints: {route.total_checkpoints}</p>

                  {route.route_number === result.recommended_route && (
                    <strong className="recommended-label">
                      Recommended Route
                    </strong>
                  )}
                </article>
              ))}
            </div>
          </section>
        )}
      </main>
    </div>
  );
}

export default App;
