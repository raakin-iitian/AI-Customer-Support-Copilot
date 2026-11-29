from openai import OpenAI
from src.config import LLM_API_KEY, LLM_BASE_URL, LLM_MODEL

SYSTEM_PROMPT = """You are a careful customer-support assistant. Answer only from the supplied knowledge-base context. If it does not contain the answer, say you cannot find the information and direct the user to support. Never invent policies or account details. Never ask for passwords or one-time codes."""


def generate_answer(question, retrieved):
    if not retrieved:
        return "I couldn't find relevant information in the support knowledge base. Please contact customer support."
    context = "\n\n".join(f"Source: {item['title']}\n{item['content']}" for item in retrieved)
    if not LLM_API_KEY:
        excerpts = "\n\n".join(f"**{item['title']}**\n{item['content']}" for item in retrieved)
        return "LLM_API_KEY is not configured; the app is in retrieval-only mode. Add a provider key to .env for generated answers.\n\n" + excerpts
    client = OpenAI(api_key=LLM_API_KEY, base_url=LLM_BASE_URL)
    response = client.chat.completions.create(model=LLM_MODEL, temperature=0.2, messages=[{"role":"system","content":SYSTEM_PROMPT},{"role":"user","content":f"Knowledge-base context:\n{context}\n\nCustomer question: {question}"}])
    return response.choices[0].message.content or "I couldn't generate a response."
