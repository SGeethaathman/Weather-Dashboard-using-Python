import streamlit as st
import requests
import pandas as pd
from datetime import datetime, timedelta

# ------------------- IP Location -------------------
def get_ip_location():
    try:
        res = requests.get("https://ipapi.co/json/", timeout=5)
        if res.status_code == 200:
            data = res.json()
            return data.get("latitude"), data.get("longitude")
    except:
        pass
    return None, None


# ------------------- Weather -------------------
def get_weather(lat, lon):
    API_KEY = "06c921750b9a82d8f5d1294e1586276f"
    url = f"https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={API_KEY}"

    res = requests.get(url, timeout=5).json()

    if res.get("cod") != 200:
        return None

    offset = res.get("timezone", 0)

    sunrise = datetime.utcfromtimestamp(res["sys"]["sunrise"]) + timedelta(seconds=offset)
    sunset = datetime.utcfromtimestamp(res["sys"]["sunset"]) + timedelta(seconds=offset)

    return {
        "city": res.get("name", "Unknown"),
        "country": res["sys"].get("country", "N/A"),
        "temp": int(res["main"]["temp"] - 273.15),
        "feels": int(res["main"]["feels_like"] - 273.15),
        "min": int(res["main"]["temp_min"] - 273.15),
        "max": int(res["main"]["temp_max"] - 273.15),
        "pressure": res["main"]["pressure"],
        "humidity": res["main"]["humidity"],
        "wind": res["wind"]["speed"],
        "desc": res["weather"][0]["description"].capitalize(),
        "sunrise": sunrise.strftime("%I:%M %p"),
        "sunset": sunset.strftime("%I:%M %p"),
    }


# ------------------- APP -------------------
def main():
    st.set_page_config("Weather App", "🌤️", layout="centered")

    st.title("🌤️ Real-Time Weather App")

    if "coords" not in st.session_state:
        st.session_state.coords = None

    method = st.radio("Choose location method", ["Automatic (IP)", "Manual"])

    if method == "Manual":
        c1, c2 = st.columns(2)
        with c1:
            lat = st.number_input("Latitude", value=13.0827)
        with c2:
            lon = st.number_input("Longitude", value=80.2707)

        if st.button("Use Coordinates"):
            st.session_state.coords = (lat, lon)

    else:
        if st.button("Detect My Location"):
            lat, lon = get_ip_location()
            if lat and lon:
                st.session_state.coords = (lat, lon)
                st.success("Location detected")

    if st.session_state.coords:
        lat, lon = st.session_state.coords

        # Map
        df = pd.DataFrame([{"lat": lat, "lon": lon}])
        st.map(df, zoom=10, use_container_width=True)

        weather = get_weather(lat, lon)

        if weather:
            st.markdown(f"## 📍 {weather['city']}, {weather['country']}")
            st.markdown(f"### 🌡️ {weather['temp']}°C — {weather['desc']}")
            st.write(f"Feels like: **{weather['feels']}°C**")

            col1, col2, col3 = st.columns(3)

            with col1:
                st.subheader("Temperature")
                st.write(f"Min: {weather['min']}°C")
                st.write(f"Max: {weather['max']}°C")

            with col2:
                st.subheader("Atmosphere")
                st.write(f"Pressure: {weather['pressure']} hPa")
                st.write(f"Humidity: {weather['humidity']}%")
                st.write(f"Wind: {weather['wind']} m/s")

            with col3:
                st.subheader("Sun Times")
                st.write(f"Sunrise: {weather['sunrise']}")
                st.write(f"Sunset: {weather['sunset']}")

            if st.button("🔄 Refresh Weather"):
                st.experimental_rerun()

    st.caption("Made by Gman")


if __name__ == "__main__":
    main()
