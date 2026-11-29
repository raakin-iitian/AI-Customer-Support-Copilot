# AI Customer Support Copilot

An LLM-powered customer-support assistant using Retrieval-Augmented Generation (RAG), Python, FastAPI, Sentence Transformers, Streamlit and an OpenAI-compatible LLM API.

## Features
- Semantic retrieval from a Markdown support knowledge base.
- Grounded LLM answers with retrieved source titles.
- Safe fallback when the knowledge base lacks an answer.
- FastAPI chat, health and knowledge-base reload endpoints.
- Streamlit chat interface.
- Retrieval evaluation script and basic tests.

## Setup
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

## Run the API
```bash
uvicorn api.main:app --reload
```
Open http://127.0.0.1:8000/docs for interactive API documentation.

## Run the chat interface
In a second terminal with the virtual environment activated:
```bash
streamlit run streamlit_app.py
```

## Run retrieval evaluation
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
- `evaluation/evaluate.py` — retrieval smoke test
- `tests/test_rag.py` — basic knowledge-base test

## Important
The included policies and support articles are fictional examples. Replace them with verified company documentation before real use. Do not enter passwords, payment-card data or confidential customer information. LLM output can be wrong and must be reviewed. This is a learning/demo project, not a production-hardened support system.

## License
MIT
