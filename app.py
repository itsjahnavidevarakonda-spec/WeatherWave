import os
import requests
from flask import Flask, render_template, request, jsonify
from datetime import datetime

app = Flask(__name__)

# ─── Config ───────────────────────────────────────────────────────────────────
API_KEY = os.environ.get("OPENWEATHER_API_KEY", "your_api_key_here")
BASE_URL = "https://api.openweathermap.org/data/2.5"
GEO_URL = "https://api.openweathermap.org/geo/1.0"


# ─── Helpers ──────────────────────────────────────────────────────────────────
def kelvin_to_celsius(k):
    return round(k - 273.15, 1)


def kelvin_to_fahrenheit(k):
    return round((k - 273.15) * 9 / 5 + 32, 1)


def get_wind_direction(degrees):
    dirs = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
    return dirs[round(degrees / 45) % 8]


def format_time(unix_ts, offset=0):
    """Convert UTC unix timestamp + timezone offset to local HH:MM."""
    return datetime.utcfromtimestamp(unix_ts + offset).strftime("%H:%M")


def parse_current(data):
    offset = data.get("timezone", 0)
    return {
        "city":        data["name"],
        "country":     data["sys"]["country"],
        "temp_c":      kelvin_to_celsius(data["main"]["temp"]),
        "temp_f":      kelvin_to_fahrenheit(data["main"]["temp"]),
        "feels_c":     kelvin_to_celsius(data["main"]["feels_like"]),
        "feels_f":     kelvin_to_fahrenheit(data["main"]["feels_like"]),
        "temp_min_c":  kelvin_to_celsius(data["main"]["temp_min"]),
        "temp_max_c":  kelvin_to_celsius(data["main"]["temp_max"]),
        "humidity":    data["main"]["humidity"],
        "pressure":    data["main"]["pressure"],
        "visibility":  round(data.get("visibility", 0) / 1000, 1),
        "wind_speed":  data["wind"]["speed"],
        "wind_dir":    get_wind_direction(data["wind"].get("deg", 0)),
        "description": data["weather"][0]["description"].title(),
        "icon":        data["weather"][0]["icon"],
        "icon_id":     data["weather"][0]["id"],
        "sunrise":     format_time(data["sys"]["sunrise"], offset),
        "sunset":      format_time(data["sys"]["sunset"], offset),
        "clouds":      data.get("clouds", {}).get("all", 0),
        "local_time":  format_time(int(datetime.utcnow().timestamp()), offset),
        "lat":         data["coord"]["lat"],
        "lon":         data["coord"]["lon"],
    }


def parse_forecast(data):
    daily = {}
    for item in data["list"]:
        date_str = datetime.utcfromtimestamp(item["dt"]).strftime("%Y-%m-%d")
        label    = datetime.utcfromtimestamp(item["dt"]).strftime("%a, %b %d")
        if date_str not in daily:
            daily[date_str] = {
                "label":       label,
                "temp_min_c":  999,
                "temp_max_c":  -999,
                "icon":        item["weather"][0]["icon"],
                "description": item["weather"][0]["description"].title(),
                "humidity":    item["main"]["humidity"],
                "wind_speed":  item["wind"]["speed"],
            }
        d = daily[date_str]
        t_min = kelvin_to_celsius(item["main"]["temp_min"])
        t_max = kelvin_to_celsius(item["main"]["temp_max"])
        d["temp_min_c"] = min(d["temp_min_c"], t_min)
        d["temp_max_c"] = max(d["temp_max_c"], t_max)

    days = list(daily.values())[:5]   # 5-day forecast
    for d in days:
        d["temp_min_f"] = round(d["temp_min_c"] * 9 / 5 + 32, 1)
        d["temp_max_f"] = round(d["temp_max_c"] * 9 / 5 + 32, 1)
    return days


# ─── Routes ───────────────────────────────────────────────────────────────────
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/weather")
def weather():
    city  = request.args.get("city", "").strip()
    units = request.args.get("units", "C")

    if not city:
        return render_template("index.html", error="Please enter a city name.")

    try:
        # Current weather
        cur_resp = requests.get(
            f"{BASE_URL}/weather",
            params={"q": city, "appid": API_KEY},
            timeout=8
        )
        if cur_resp.status_code == 404:
            return render_template("index.html", error=f'City "{city}" not found. Try another name.')
        cur_resp.raise_for_status()
        current = parse_current(cur_resp.json())

        # 5-day forecast
        fct_resp = requests.get(
            f"{BASE_URL}/forecast",
            params={"q": city, "appid": API_KEY},
            timeout=8
        )
        fct_resp.raise_for_status()
        forecast = parse_forecast(fct_resp.json())

        return render_template(
            "weather.html",
            current=current,
            forecast=forecast,
            units=units,
            query=city,
        )

    except requests.exceptions.Timeout:
        return render_template("index.html", error="Request timed out. Check your connection.")
    except requests.exceptions.RequestException as e:
        return render_template("index.html", error=f"API error: {str(e)}")


@app.route("/api/weather")
def api_weather():
    """JSON endpoint for live refresh (called by JS every 5 min)."""
    city = request.args.get("city", "")
    if not city:
        return jsonify({"error": "No city provided"}), 400
    try:
        resp = requests.get(
            f"{BASE_URL}/weather",
            params={"q": city, "appid": API_KEY},
            timeout=8
        )
        resp.raise_for_status()
        return jsonify(parse_current(resp.json()))
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
