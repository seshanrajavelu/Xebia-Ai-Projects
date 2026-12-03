import requests
from flask import Flask, render_template, request

app = Flask(__name__)

import os
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "<your-openrouter-api-key>")
API_URL = "https://openrouter.ai/api/v1/chat/completions"


def get_weather(city: str) -> str:
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
    }
    payload = {
        "model": "nvidia/nemotron-3.5-lightning:free",
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are a weather assistant. When asked about weather for a city, "
                    "provide a realistic and concise weather report including temperature, "
                    "conditions, humidity, and wind speed. Use metric units."
                ),
            },
            {"role": "user", "content": f"What is the current weather in {city}?"},
        ],
    }
    response = requests.post(API_URL, headers=headers, json=payload)
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"]


@app.route("/", methods=["GET", "POST"])
def index():
    weather = None
    error = None
    city = ""
    if request.method == "POST":
        city = request.form.get("city", "").strip()
        if city:
            try:
                weather = get_weather(city)
            except Exception as e:
                error = str(e)
    return render_template("index.html", weather=weather, error=error, city=city)


if __name__ == "__main__":
    app.run(debug=True)
