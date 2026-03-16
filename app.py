from flask import Flask, render_template, request, jsonify
import requests
import google.generativeai as genai
from dotenv import load_dotenv
import os
import logging
import sqlite3
from datetime import datetime

# -------------------------------------
# SETUP LOGGING
# -------------------------------------
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# -------------------------------------
# LOAD ENVIRONMENT VARIABLES
# -------------------------------------
load_dotenv()
app.secret_key = os.getenv("FLASK_SECRET_KEY")
WEATHER_API_KEY = os.getenv("WEATHER_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

logger.debug(f"Loaded FLASK_SECRET_KEY: {app.secret_key}")
logger.debug(f"Loaded WEATHER_API_KEY: {WEATHER_API_KEY}")
logger.debug(f"Loaded GEMINI_API_KEY: {GEMINI_API_KEY}")

if not WEATHER_API_KEY:
    logger.error("❌ WEATHER_API_KEY is missing from .env file")
if not GEMINI_API_KEY:
    logger.error("❌ GEMINI_API_KEY is missing from .env file")

# -------------------------------------
# CONFIGURE GEMINI API
# -------------------------------------
try:
    genai.configure(api_key=GEMINI_API_KEY)

    # Try preferred models in order
    preferred_models = [
        "gemini-2.5-flash",        # fastest general-purpose model
        "gemini-flash-latest",     # stable flash alias
        "gemini-pro-latest"        # reliable pro fallback
    ]

    model = None
    for model_name in preferred_models:
        try:
            model = genai.GenerativeModel(model_name)
            logger.debug(f"✅ Using Gemini model: {model_name}")
            break
        except Exception as e:
            logger.warning(f"⚠️ Model {model_name} unavailable: {e}")
            continue

    if model is None:
        raise RuntimeError("No supported Gemini model available")

    logger.debug("Gemini API configured successfully")

except Exception as e:
    logger.error(f"❌ Failed to configure Gemini API: {e}")
    model = None  # prevent crashes if initialization fails

# -------------------------------------
# DATABASE SETUP
# -------------------------------------
def get_db_connection():
    conn = sqlite3.connect("w.db")
    conn.row_factory = sqlite3.Row
    return conn

with get_db_connection() as conn:
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        city TEXT NOT NULL,
        date DATETIME DEFAULT CURRENT_TIMESTAMP,
        temperature REAL,
        humidity INTEGER,
        description TEXT,
        wind_speed REAL
    )''')
    conn.commit()

# -------------------------------------
# ROUTES
# -------------------------------------

# Home route
@app.route("/", methods=["GET"])
def home():
    logger.debug("🏠 Home route hit")
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT city, date, temperature, humidity, description, wind_speed FROM history ORDER BY date DESC LIMIT 10")
        history_data = cursor.fetchall()
    return render_template("home.html", weather_data=None, error=None, history_data=history_data)

# Weather route
@app.route("/weather", methods=["POST"])
def get_weather():
    logger.debug("🌦️ Weather route hit")
    city = request.form.get("city")

    if not city or not city.strip():
        return '<p class="error">Please enter a valid city name.</p>'

    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={WEATHER_API_KEY}&units=metric"

    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()

        if data["cod"] == 200:
            weather_data = {
                "city": city,
                "temperature": data["main"]["temp"],
                "humidity": data["main"]["humidity"],
                "description": data["weather"][0]["description"],
                "wind_speed": data["wind"]["speed"]
            }

            with get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO history (city, date, temperature, humidity, description, wind_speed) VALUES (?, ?, ?, ?, ?, ?)",
                    (city, datetime.now(), weather_data["temperature"], weather_data["humidity"],
                     weather_data["description"], weather_data["wind_speed"])
                )
                conn.commit()

            return render_template("weather_snippet.html", weather_data=weather_data)
        else:
            return '<p class="error">City not found.</p>'

    except requests.RequestException as e:
        logger.error(f"🌩️ Weather API error: {e}")
        return f'<p class="error">Error fetching weather data: {str(e)}</p>'

# Chatbot route
@app.route("/chatbot", methods=["POST"])
def chatbot():
    logger.debug("💬 Chatbot route hit")
    user_message = request.form.get("message")

    if not user_message or not user_message.strip():
        return jsonify({"response": "Please enter a message."})

    if model is None:
        return jsonify({"response": "Gemini model not initialized. Check API configuration."})

    try:
        logger.debug(f"User message: {user_message}")
        response = model.generate_content(user_message)
        bot_response = response.text.strip()
        logger.debug(f"🤖 Chatbot response: {bot_response}")
        return jsonify({"response": bot_response})

    except Exception as e:
        logger.error(f"🚨 Chatbot API error: {e}")
        return jsonify({"response": f"Error: {str(e)}"})

# -------------------------------------
# RUN APP
# -------------------------------------
if __name__ == "__main__":
    app.run(debug=True)
