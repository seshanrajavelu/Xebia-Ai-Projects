import requests

import os
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "<your-openrouter-api-key>")
API_URL = "https://openrouter.ai/api/v1/chat/completions"

def get_weather(city: str) -> str:
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
    }
    payload = {
        "model": "openai/gpt-4o",
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are a weather assistant. When asked about weather for a city, "
                    "provide a realistic and concise weather report including temperature, "
                    "conditions, humidity, and wind speed. Use metric units."
                ),
            },
            {
                "role": "user",
                "content": f"What is the current weather in {city}?",
            },
        ],
    }

    response = requests.post(API_URL, headers=headers, json=payload)
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"]


def main():
    print("=== AI Weather App (Powered by OpenRouter + GPT-4o) ===\n")
    while True:
        city = input("Enter city name (or 'quit' to exit): ").strip()
        if city.lower() == "quit":
            print("Goodbye!")
            break
        if not city:
            print("Please enter a valid city name.\n")
            continue
        print(f"\nFetching weather for '{city}'...\n")
        try:
            result = get_weather(city)
            print(f"Weather Report:\n{result}\n")
        except requests.exceptions.HTTPError as e:
            print(f"API Error: {e}\n")
        except Exception as e:
            print(f"Error: {e}\n")


if __name__ == "__main__":
    main()
