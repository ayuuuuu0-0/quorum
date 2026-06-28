# QUORUM — Multi-Agent Orchestration System

> Multi-agent system where agents reach quorum on complex tasks

---

## Tech Stack

- **Agents** — LangGraph, Python 3.12
- **LLM** — Gemini 2.0 Flash / Gemini 2.5 Pro
- **Memory** — Redis (working state), PostgreSQL + pgvector (episodic), Qdrant (semantic)
- **Streaming** — Kafka
- **API** — FastAPI
- **Infra** — Docker Compose

---

## Folder Structure

```
quorum/
│
├── agents/
│   ├── __init__.py
│   ├── base.py              # BaseAgent class all agents inherit
│   ├── planner.py
│   ├── researcher.py
│   ├── coder.py
│   ├── critic.py
│   ├── synthesizer.py
│   └── memory_agent.py
│
├── graph/
│   ├── __init__.py
│   ├── builder.py           # LangGraph graph construction
│   └── router.py            # confidence-score based dynamic routing
│
├── llm/
│   ├── __init__.py
│   ├── base.py              # BaseLLMProvider abstract class
│   └── gemini_provider.py   # Gemini Flash + Pro implementation
│
├── memory/
│   ├── __init__.py
│   ├── working.py           # Redis — current task state
│   ├── episodic.py          # pgvector — past task trajectories
│   └── semantic.py          # Qdrant — document/tool knowledge base
│
├── streaming/
│   ├── __init__.py
│   └── kafka_producer.py    # publishes agent actions to Kafka topic
│
├── api/
│   ├── __init__.py
│   └── main.py              # FastAPI entrypoint
│
├── core/
│   ├── __init__.py
│   ├── config.py            # env vars, model names, thresholds
│   └── state.py             # shared AgentState TypedDict for LangGraph
│
├── docker/
│   ├── postgres/
│   │   └── init.sql         # pgvector extension + tables
│   └── kafka/
│       └── topics.sh        # topic creation script
│
├── tests/
│   ├── test_agents.py
│   ├── test_router.py
│   └── test_memory.py
│
├── .env.example
├── docker-compose.yml
├── requirements.txt
└── README.md
```

---

## Quickstart

### 1. Clone the repo

```bash
git clone https://github.com/ayuuuuu0-0/quorum.git
cd quorum
```

### 2. Create virtual environment

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Set up environment variables

```bash
cp .env.example .env
```

Edit `.env`:

```env
GEMINI_API_KEY=your_gemini_api_key_here

POSTGRES_URL=postgresql://postgres:password@localhost:5432/quorum
REDIS_URL=redis://localhost:6379
QDRANT_URL=http://localhost:6333

KAFKA_BROKER=localhost:9092
KAFKA_TOPIC=quorum-trajectories

CONFIDENCE_THRESHOLD=0.7        # below this, router escalates to Pro
```

### 4. Spin up infrastructure

```bash
docker-compose up -d
```

This starts: PostgreSQL + pgvector, Redis, Qdrant, Kafka + Zookeeper

### 5. Run database migrations

```bash
psql $POSTGRES_URL -f docker/postgres/init.sql
```

### 6. Start the API

```bash
uvicorn api.main:app --reload --port 8000
```

API docs available at `http://localhost:8000/docs`

---

## docker-compose.yml

```yaml
version: "3.9"

services:
  postgres:
    image: pgvector/pgvector:pg16
    environment:
      POSTGRES_DB: quorum
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: password
    ports:
      - "5432:5432"
    volumes:
      - pg_data:/var/lib/postgresql/data
      - ./docker/postgres/init.sql:/docker-entrypoint-initdb.d/init.sql

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

  qdrant:
    image: qdrant/qdrant
    ports:
      - "6333:6333"
    volumes:
      - qdrant_data:/qdrant/storage

  zookeeper:
    image: confluentinc/cp-zookeeper:7.5.0
    environment:
      ZOOKEEPER_CLIENT_PORT: 2181

  kafka:
    image: confluentinc/cp-kafka:7.5.0
    depends_on:
      - zookeeper
    ports:
      - "9092:9092"
    environment:
      KAFKA_BROKER_ID: 1
      KAFKA_ZOOKEEPER_CONNECT: zookeeper:2181
      KAFKA_ADVERTISED_LISTENERS: PLAINTEXT://localhost:9092
      KAFKA_OFFSETS_TOPIC_REPLICATION_FACTOR: 1

volumes:
  pg_data:
  qdrant_data:
```

---

## requirements.txt

```
langgraph>=0.2.0
langchain>=0.2.0
google-generativeai>=0.7.0
fastapi>=0.111.0
uvicorn>=0.30.0
redis>=5.0.0
asyncpg>=0.29.0
pgvector>=0.3.0
qdrant-client>=1.9.0
kafka-python>=2.0.0
pydantic>=2.7.0
pydantic-settings>=2.3.0
python-dotenv>=1.0.0
```

---

## Roadmap

- [ ] Planner + Researcher agent wired into LangGraph
- [ ] Confidence-based router
- [ ] Redis working memory
- [ ] pgvector episodic retrieval
- [ ] Qdrant semantic search
- [ ] Critic + retry loop
- [ ] Kafka trajectory streaming
- [ ] FastAPI endpoints
- [ ] Tests