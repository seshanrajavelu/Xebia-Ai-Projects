# 🌤 AI Weather App

A Flask-based web application that uses OpenRouter's API with free LLM models to generate weather reports for any city.

---

## 📁 Project Structure

```
weather-app/
├── app.py               # Flask backend - handles routes and API calls
├── weather.py           # CLI version of the weather app
├── requirements.txt     # Python dependencies
├── templates/
│   └── index.html       # Frontend UI (HTML + CSS)
└── README.md            # Project documentation
```

---

## ⚙️ Prerequisites

- Python 3.8+
- An [OpenRouter](https://openrouter.ai) account with an API key

---

## 🚀 Getting Started

### 1. Clone or navigate to the project folder

```bash
cd weather-app
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure your API key

Open `app.py` and replace the placeholder with your OpenRouter API key:

```python
OPENROUTER_API_KEY = "<your-openrouter-api-key>"
```

> ⚠️ Never commit your real API key to version control. Use environment variables in production.

### 4. Run the app

```bash
python app.py
```

### 5. Open in browser

```
http://127.0.0.1:5000
```

---

## 🔧 Configuration

| Variable            | Location  | Description                          |
|---------------------|-----------|--------------------------------------|
| `OPENROUTER_API_KEY`| `app.py`  | Your OpenRouter API key              |
| `model`             | `app.py`  | LLM model to use (see below)         |

### Available Free Models on OpenRouter

| Model ID                            | Provider |
|-------------------------------------|----------|
| `nvidia/nemotron-3.5-lightning:free`| NVIDIA   |
| `google/gemma-4-31b-it:free`        | Google   |
| `liquid/lfm-3-1.7b:free`            | Liquid   |
| `mistralai/mistral-7b-instruct:free`| Mistral  |

> If you hit a `429 Too Many Requests` error, switch to a different free model in `app.py`.

---

## 🌐 API Reference

The app calls the OpenRouter Chat Completions endpoint:

```
POST https://openrouter.ai/api/v1/chat/completions
```

**Headers:**
```
Content-Type: application/json
Authorization: Bearer <OPENROUTER_API_KEY>
```

**Payload:**
```json
{
  "model": "nvidia/nemotron-3.5-lightning:free",
  "messages": [
    { "role": "system", "content": "You are a weather assistant..." },
    { "role": "user",   "content": "What is the current weather in London?" }
  ]
}
```

---

## 🖥️ CLI Usage (Alternative)

You can also run the terminal version:

```bash
python weather.py
```

---

## 🐛 Common Errors

| Error | Cause | Fix |
|-------|-------|-----|
| `402 Payment Required` | No credits on OpenRouter | Use a free model or top up credits |
| `404 Not Found` | Wrong model name | Check model ID on [openrouter.ai/models](https://openrouter.ai/models) |
| `429 Too Many Requests` | Rate limit hit on free model | Wait a moment or switch to another free model |

---

## 🔒 Security Notes

- Never hardcode API keys in production code
- Use environment variables instead:

```python
import os
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
```

Then set it in your terminal:

```bash
# Windows
set OPENROUTER_API_KEY=your-key-here

# Mac/Linux
export OPENROUTER_API_KEY=your-key-here
```

---

## 📦 Dependencies

| Package    | Purpose              |
|------------|----------------------|
| `flask`    | Web framework        |
| `requests` | HTTP API calls       |
