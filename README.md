# Shipping Operations Assistant

Built by **ABOU KHECHFE Yehya**.

This is officially my last project of 2026. I finished it on December 30th, so if it has bugs, they belong to last year's me.

---

## The project idea

An **internal chatbot for a delivery company**. Employees and managers ask questions in plain language, and an AI agent answers using the company's shipping data:

- "What is the status of shipment SHP-1020?"
- "Which shipments are delayed, and what should we do?"
- "Which branch has the most returns?"
- "How much money is still pending?"

The agent does not invent numbers: it calls the shipping API through **tools**, reads the real data, then answers. For operational questions, it also returns **key metrics**, **alerts**, **proposed actions** and **draft messages**. Nothing is sent or changed without a human reviewing it first.

---

## Project structure

```
shipping_project/
├── docker-compose.yml        # launches both services
│
├── shipping-api-mock/        # fictive shipping API (fake company data)
│   ├── main.py
│   ├── Dockerfile
│   └── pyproject.toml
│
└── shipping-chatbot/         # the AI agent and its interface
    ├── Agent/
    │   ├── agent.py          # the agent, its instructions and its tools
    │   ├── deps.py           # dependencies passed to the tools
    │   └── models.py         # structured output (OperationsAnswer)
    ├── clients/
    │   └── shipping_api.py   # async client that calls the shipping API
    ├── app.py                # Streamlit chat interface
    ├── Dockerfile
    └── pyproject.toml
```

### How it works

```
Employee → Streamlit (app.py) → Pydantic AI agent → tools → ShippingClient → Shipping API 
                                       ↓
                               LLM on Groq writes the answer
```

The **shipping API** is a mock: it serves fictive data (shipments, returns, payments, branches) so the agent can be built and tested without touching a real company system. Replacing it with a real API only means changing its URL and key.

### Stack

| Part | Tool |
|---|---|
| Agent framework | [Pydantic AI](https://pydantic.dev/docs/ai/) |
| LLM provider | [Groq](https://console.groq.com) |
| Chat interface | [Streamlit](https://streamlit.io) |
| Fictive data API | [FastAPI](https://fastapi.tiangolo.com) + Uvicorn |
| HTTP client | [httpx](https://www.python-httpx.org) (async) |
| Package manager | [uv](https://docs.astral.sh/uv/) |
| Deployment | Docker + Docker Compose |

---

## Screenshots

<table>
  <tr>
    <td><img src="images/image01.png" alt="Conversation screenshot 1" width="100%"></td>
    <td><img src="images/image02.png" alt="Conversation screenshot 2" width="100%"></td>
  </tr>
  <tr>
    <td><img src="images/image03.png" alt="Conversation screenshot 3" width="100%"></td>
    <td><img src="images/image04.png" alt="Conversation screenshot 4" width="100%"></td>
  </tr>
</table>

---

## How to launch the project

### 1. Get a Groq API key

1. Create a free account on the [Groq console](https://console.groq.com).
2. Go to **API Keys** and create a new key.
3. Copy it .

### 2. Put the key in a `.env` file

Create a file named `.env` in the **`shipping-chatbot`** folder:

```
shipping_project/
└── shipping-chatbot/
    └── .env      ← here
```

with this content:

```
GROQ_API_KEY=your-groq-key-here
PYDANTIC_AI_NO_BANNER=1
```

### 3. Start the services with Docker Compose

Make sure **Docker Desktop** is running, then from the `shipping_project` folder:

```bash
docker compose up --build
```

This starts two services:

| Service | What it is | Address |
|---|---|---|
| `shipping-api` | The fictive shipping API | http://localhost:8000/docs |
| `shipping-chatbot` | The Streamlit chat interface | http://localhost:8501 |

Open **http://localhost:8501** and start asking questions.

### 4. Stop the project

```bash
docker compose down
```

---

## Notes

- The Groq free tier limits the number of tokens per minute. If a very large question fails (for example a full executive report), wait a minute and try again.
- After changing the code, rebuild with `docker compose up --build`.
