# ✈️ Concierge — AI Trip Planner

> A multi-agent AI system that plans real, personalized trips using live data — built with OpenAI Agents SDK, OpenTripMap, Tavily, and Gradio.

![Python](https://img.shields.io/badge/Python-3.11+-blue?style=flat-square)
![OpenAI](https://img.shields.io/badge/OpenAI_Agents_SDK-Latest-green?style=flat-square)
![Gradio](https://img.shields.io/badge/Gradio-6.0+-orange?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-yellow?style=flat-square)

---

## 📌 What It Does

Concierge is a multi-agent AI travel planner that takes a natural language trip request like:

> *"Plan a 3-day Coorg trip for 5 people on a budget"*

…and returns a **complete, real-data travel plan** including:

- **Real attractions** fetched live from OpenTripMap API
- **Current costs** searched via Tavily web search (2025 prices)
- **Live USD → INR conversion** via ExchangeRate API
- **Day-by-day itinerary** with meals, tips, and packing list

---

## 🏗️ Architecture

```
User Input (Gradio UI)
        ↓
AI Extraction (GPT-4o-mini)
  → Parses: destination, days, travelers, style
        ↓
┌─────────────────────────────────────┐
│         Agent Pipeline               │
│                                     │
│  Places Agent  →  OpenTripMap API   │
│  Budget Agent  →  Tavily Search     │
│                →  ExchangeRate API  │
│  Itinerary Agent → OpenAI GPT-4o   │
└─────────────────────────────────────┘
        ↓
Trip Planner Orchestrator (GPT-4o)
  → Combines all data into final plan
        ↓
Formatted Output (Gradio Chat UI)
```

---

## 🤖 Multi-Agent System

| Agent | Tool | Data Source | Role |
|---|---|---|---|
| **Places Agent** | `get_places()` | OpenTripMap API | Finds real attractions with ratings |
| **Budget Agent** | `estimate_budget()` | Tavily + ExchangeRate | Searches live 2025 costs |
| **Itinerary Agent** | `generate_itinerary()` | GPT-4o | Builds day-by-day plan |
| **Orchestrator** | — | All above | Formats final response |

Each agent runs **independently and in sequence** — no hardcoded data anywhere.

---

## 🚀 Setup & Installation

### 1. Clone the repository

```bash
git clone https://github.com/23f3003413/EMO-
cd EMO-
```

### 2. Create a virtual environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Get your API keys (all free tiers available)

| API | Get Key | Free Tier |
|---|---|---|
| OpenAI | [platform.openai.com](https://platform.openai.com/api-keys) | Pay per use |
| OpenTripMap | [opentripmap.com](https://opentripmap.com/) | 5,000 req/day |
| Tavily | [tavily.com](https://tavily.com/) | 1,000 searches/month |
| ExchangeRate | [open.er-api.com](https://open.er-api.com) | Unlimited, no key |

### 5. Create `.env` file

```
OPENAI_API_KEY=sk-proj-...
OPENTRIPMAP_KEY=your_key_here
TAVILY_API_KEY=tvly-...
```

### 6. Verify all APIs work

```bash
python test_apis.py
```

You should see 4 green checkmarks.

---

## ▶️ Running the App

### Gradio UI (recommended)

```bash
python app.py
```

Open `http://localhost:7860` in your browser.

### Terminal mode

```bash
python main.py
```

---

## 📁 Project Structure

```
ai_trip_planner/
│
├── app.py                    # Gradio UI — main entry point
├── main.py                   # Terminal mode
├── test_apis.py              # API health check
├── requirements.txt
├── .env                      # Your API keys (never commit this)
│
├── trip_agents/              # OpenAI Agents SDK agents
│   ├── __init__.py
│   ├── orchestrator.py       # Trip Planner Orchestrator
│   ├── places_agent.py       # Places Agent
│   ├── budget_agent.py       # Budget Agent
│   └── itinerary_agent.py    # Itinerary Agent
│
├── tools/                    # Tool functions (called by agents)
│   ├── __init__.py
│   ├── places.py             # get_places() → OpenTripMap API
│   ├── budget.py             # estimate_budget() → Tavily + ExchangeRate
│   └── itinerary.py          # generate_itinerary()
│
└── memory/
    ├── __init__.py
    └── store.py              # TripMemory class
```

---

## 💬 Example Queries

```
"Plan a 3 day Goa trip for 4 friends, budget"
"5 days in Paris for a couple, moderate"
"7 day luxury Tokyo solo trip"
"Weekend in Coorg for 6 people"
```

After getting a plan, try follow-ups:
```
"Make it cheaper"
"Add 2 more days"
"Focus on food spots"
"Upgrade to luxury"
```

---

## 🛠️ Technologies Used

- **[OpenAI Agents SDK](https://github.com/openai/openai-agents-python)** — Multi-agent orchestration
- **[Gradio](https://gradio.app/)** — Web UI
- **[OpenTripMap API](https://opentripmap.com/)** — Real place data
- **[Tavily](https://tavily.com/)** — AI-powered web search for live prices
- **[open.er-api.com](https://open.er-api.com)** — Live currency exchange rates
- **[httpx](https://www.python-httpx.org/)** — Async HTTP client

---

## 📋 Requirements

```
openai-agents>=0.0.7
gradio>=6.0.0
pydantic>=2.0.0
python-dotenv>=1.0.0
httpx>=0.27.0
tavily-python>=0.3.0
```

---

## ⚠️ Notes

- Never commit your `.env` file — it contains secret API keys
- The `.gitignore` already excludes it
- Tavily free tier: 1,000 searches/month. Each budget estimation uses ~4 searches
- First run takes 30–50 seconds — the agents are hitting 3 real APIs in sequence

---

## 👤 Author

**Ritik** — IIT Madras BS + BTech Student  
Built as part of an OpenAI Agents SDK assignment.

---

## 📄 License

MIT License — free to use and modify.
