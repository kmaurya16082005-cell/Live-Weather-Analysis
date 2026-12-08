import streamlit as st
import pandas as pd
import requests

st.set_page_config(
    page_title="Live Weather Analysis",
    page_icon="🌤️",
    layout="wide"
)

st.title("🌤️ Live Weather Analysis System")
st.write("Get live weather information for any city.")

city = st.text_input("Enter City Name", "Mau")

if st.button("Get Weather"):
    if not city.strip():
        st.error("Please Enter City Name")
    else:
        try:
            geo_url = "https://geocoding-api.open-meteo.com/v1/search"

            geo_params = {
                "name": city,
                "count": 1,
                "language": "en",
                "format": "json"
            }

            geo_response = requests.get(
                geo_url, params=geo_params, timeout=20
            )
            geo_response.raise_for_status()
            geo = geo_response.json()

            if geo.get("results"):
                place = geo["results"][0]

                lat = place["latitude"]
                lon = place["longitude"]

                weather_url = "https://api.open-meteo.com/v1/forecast"

                params = {
                    "latitude": lat,
                    "longitude": lon,
                    "current": [
                        "temperature_2m",
                        "relative_humidity_2m",
                        "precipitation",
                        "wind_speed_10m"
                    ],
                    "hourly": ["temperature_2m"],
                    "forecast_days": 1,
                    "timezone": "auto"
                }

                response = requests.get(
                    weather_url, params=params, timeout=20
                )
                response.raise_for_status()
                data = response.json()

                current = data["current"]

                st.subheader(
                    f"Weather in {place['name']}, "
                    f"{place.get('country', '')}"
                )

                c1, c2, c3, c4 = st.columns(4)

                c1.metric(
                    "Temperature",
                    f"{current['temperature_2m']} °C"
                )
                c2.metric(
                    "Humidity",
                    f"{current['relative_humidity_2m']} %"
                )
                c3.metric(
                    "Rainfall",
                    f"{current['precipitation']} mm"
                )
                c4.metric(
                    "Wind Speed",
                    f"{current['wind_speed_10m']} km/h"
                )

                df = pd.DataFrame({
                    "Time": data["hourly"]["time"],
                    "Temperature": data["hourly"]["temperature_2m"]
                })

                st.subheader("24-Hour Temperature Forecast")
                st.line_chart(df.set_index("Time")["Temperature"])

                st.success("Weather Data Loaded Successfully!")

            else:
                st.error("City Not Found. Please Try Again.")

        except Exception as e:
            st.error(f"Error: {e}")
          
