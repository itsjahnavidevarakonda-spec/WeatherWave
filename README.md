# SkyPulse — Real-Time Weather Dashboard

A full-stack weather dashboard built with **Python (Flask)**, **Jinja2 templating**, and vanilla CSS/JS.  
Fetches live data from the **OpenWeatherMap API** — current conditions + 5-day forecast.

---

## Features

- **Real-time weather** — current temp, feels like, humidity, wind, pressure, visibility, UV, sunrise/sunset
- **5-day forecast** with daily high/low
- **°C / °F toggle** — persists through navigation
- **Live refresh** — background fetch every 5 minutes, no page reload
- **Responsive** — works on mobile, tablet, desktop
- **REST JSON endpoint** — `/api/weather?city=London` returns structured JSON

---

## Project Structure

```
weather_dashboard/
├── app.py                  ← Flask app, routes, API logic, JSON parsing
├── requirements.txt
├── .env.example            ← Copy to .env and add your API key
├── .gitignore
├── static/
│   ├── css/
│   │   └── style.css       ← Design system, responsive layout
│   └── js/
│       └── main.js         ← Live refresh, countdown, animations
└── templates/
    ├── index.html          ← Landing / search page
    └── weather.html        ← Full dashboard with cards
```

---

## Quick Start

### 1. Clone & enter the directory
```bash
git clone <your-repo-url>
cd weather_dashboard
```

### 2. Create a virtual environment
```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Add your API key
```bash
cp .env.example .env
# Edit .env → set OPENWEATHER_API_KEY=<your_key>
```

Get a **free** API key at https://openweathermap.org/api  
(Current Weather + 5-day Forecast are both free tier)

### 5. Run the app
```bash
python app.py
```

Open http://localhost:5000 in your browser.

---

## API Endpoints

| Method | Route | Description |
|--------|-------|-------------|
| GET | `/` | Landing / search page |
| GET | `/weather?city=Mumbai&units=C` | Full dashboard |
| GET | `/api/weather?city=Mumbai` | JSON response (for live refresh) |

---

## Skills Demonstrated

| Skill | Where |
|-------|-------|
| REST API integration | `app.py` — `requests.get()` calls to OpenWeatherMap |
| JSON parsing | `parse_current()` / `parse_forecast()` helpers |
| Jinja2 templating | `templates/*.html` — loops, conditionals, filters |
| Full-stack web dev | Flask routes + HTML/CSS/JS front end |
| Responsive UI | CSS Grid + media queries in `style.css` |
| Live data updates | `main.js` — `fetch()` polling every 5 min |
| Error handling | HTTP status checks, timeout handling, user-friendly messages |
