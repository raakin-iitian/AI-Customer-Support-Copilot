# AI Customer Support Copilot

An LLM-powered customer-support assistant using Retrieval-Augmented Generation (RAG), Python, FastAPI, Sentence Transformers, Streamlit and an OpenAI-compatible LLM API.

## Features
- Semantic retrieval from a Markdown support knowledge base.
- Grounded LLM answers with retrieved source titles.
- Safe fallback when the knowledge base lacks an answer.
- FastAPI chat, health and knowledge-base reload endpoints.
- Streamlit chat interface.
- Retrieval evaluation script and basic tests.
- Dockerfile and Docker Compose setup for the API and chat UI.

## Setup (local Python)
Python 3.10+ is required.

```bash
git clone https://github.com/raakin-iitian/AI-Customer-Support-Copilot.git
cd AI-Customer-Support-Copilot
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
```

Add your LLM provider API key to `.env`. Groq is the default OpenAI-compatible endpoint. Without a key, the app still works in retrieval-only mode.

## Run with Docker (API + Streamlit)
Install and start Docker Desktop, then from the repository root:

```bash
cp .env.example .env
# Optional: add your LLM_API_KEY to .env for generated answers
docker compose up --build
```

- Streamlit UI: http://localhost:8501
- FastAPI docs: http://localhost:8000/docs
- API health: http://localhost:8000/health

Stop the services with `Ctrl+C`, then run `docker compose down`. The first build downloads Python packages and the embedding model, so it can take several minutes and needs an internet connection. The API health check may take a while on the first startup while the embedding model loads.

## Run without Docker
API:
```bash
uvicorn api.main:app --reload
```
Chat UI in a second terminal:
```bash
streamlit run streamlit_app.py
```
Retrieval evaluation:
```bash
python -m evaluation.evaluate
```

## API example
Send a POST request to `/chat`:
```json
{"question": "How can I reset my password?"}
```

## Add knowledge
Edit `data/knowledge_base.md`. Add each article under a Markdown heading beginning with `##`. Restart the API or call `POST /reload`.

## Project structure
- `api/main.py` — FastAPI endpoints
- `src/rag.py` — article loading, embeddings and retrieval
- `src/llm.py` — grounded LLM response generation
- `src/config.py` — environment configuration
- `data/knowledge_base.md` — fictional demo support articles
- `streamlit_app.py` — chat UI
- `Dockerfile` and `docker-compose.yml` — container build and multi-service setup
- `evaluation/evaluate.py` — retrieval smoke test
- `tests/test_rag.py` — basic knowledge-base test

## Important
The included policies and support articles are fictional examples. Replace them with verified company documentation before real use. Do not enter passwords, payment-card data or confidential customer information. LLM output can be wrong and must be reviewed. This is a learning/demo project, not a production-hardened support system.
Docker configuration has been added to the repository but must be built and tested on your machine before claiming hands-on Docker project experience.

## License
MIT
