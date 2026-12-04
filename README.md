# Solar Storm AI Agent

An AI agent that answers space-weather questions using **live NOAA data**, a **deterministic rules layer**, and **LLM explanations** from Groq.

Ask things like:
- Is there a solar storm happening right now?
- Can solar storms affect GPS?
- Is the current solar activity dangerous?

## How it works

This is a hybrid design: rules handle the facts, the LLM only explains them.

```
Question -> Intent rules -> (live question?) -> NOAA SWPC data
                                                     |
                                       Rules layer: G-scale, flare class, danger level
                                                     |
                                       Groq LLM explains using ONLY that data
                                                     |
                                                  Answer
```

1. **Intent rules** decide whether the question needs live data ("right now", "current", "dangerous") or is a general explainer ("What is a solar flare?").
2. **NOAA SWPC** provides the planetary Kp index and GOES X-ray flux (last 6 hours).
3. **Rules layer** converts raw numbers into a NOAA G-scale level (G0 to G5), a flare class (A, B, C, M, X) and a low / moderate / high danger level. No LLM involved, so no hallucinated numbers.
4. **Groq LLM** writes a plain-language answer. For live questions it only sees the processed data. For general questions it gets a short list of verified facts in its system prompt.

## Tech stack

| Technology | Purpose |
|---|---|
| Python | Main language |
| FastAPI | Backend API |
| NOAA SWPC API | Real-time space-weather data |
| Groq | LLM inference |
| Pydantic | Request/response validation |
| Swagger UI | API testing |
| Git & GitHub | Version control |

## API endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/health` | Health check |
| GET | `/status` | Processed NOAA data (Kp, G-scale, flare class, danger level), no LLM |
| POST | `/ask` | Ask a question, get an LLM-written answer |

### Example

Request:
```json
{ "question": "Is there a solar storm happening right now?" }
```

Response (shortened):
```json
{
  "intent": "live_status",
  "used_live_data": true,
  "status": {
    "kp_index": 1,
    "g_scale": "G0",
    "storm_label": "No storm",
    "peak_flare_6h": "M1.1",
    "danger_level": "moderate"
  },
  "answer": "No, there isn't a solar storm at the moment. The Kp index is 1.0 ..."
}
```
## Automation with n8n

An n8n workflow checks the agent on a schedule, alerts me on Telegram when conditions are not calm, and logs every check to Google Sheets.

```
Schedule (every 30 min) -> GET /status -> IF danger_level != low -> Telegram alert
                                  |
                                  +-> Google Sheets (append row)
```

- **Telegram alert** only fires when the rule-based danger level is moderate or high.
- **Google Sheets log** records every check (time, Kp, G-scale, flare class, danger level), which builds a small time-series dataset for analysis.
- The workflow runs locally, so FastAPI and n8n both need to be running.

![n8n workflow](docs/n8n-workflow.png)
## Setup (Windows)

```powershell
git clone https://github.com/<your-username>/solar-storm-agent.git
cd solar-storm-agent
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Create a `.env` file in the project root:

```
GROQ_API_KEY=your_groq_key_here
GROQ_MODEL=openai/gpt-oss-20b
```

Get a free key at [console.groq.com](https://console.groq.com). Model availability on Groq changes over time; if you get a `model_not_found` error, pick a current chat model from your Groq account.

Run the server:

```powershell
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs` for the Swagger UI.

## Project structure

```
app/
├── main.py               # FastAPI routes
├── schemas.py            # Pydantic models
├── config.py             # Environment settings
└── services/
    ├── noaa_services.py  # NOAA data fetchers
    ├── rules.py          # G-scale, flare class, danger level
    ├── status_service.py # Combines NOAA data + rules
    ├── llm_service.py    # Groq client and system prompt
    └── agent.py          # Intent detection and orchestration
```


## Limitations

- Intent detection is keyword-based, so unusual phrasings may be classified as general questions.
- General (non-live) answers come from the LLM plus a short verified-facts list, not a full knowledge base.
- Data comes only from NOAA SWPC. This is not an official warning system; check [swpc.noaa.gov](https://www.swpc.noaa.gov) for official alerts.

## Roadmap

- [ ] n8n workflow: scheduled checks with Telegram alerts and Google Sheets logging
- [ ] NASA DONKI integration (CMEs and flare history)
- [ ] Knowledge base for explainer questions
- [ ] Tests for the rules layer
- [x] n8n workflow: scheduled checks with Telegram alerts and Google Sheets logging
