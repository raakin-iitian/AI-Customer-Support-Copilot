from pathlib import Path
from src.rag import load_articles

def test_demo_knowledge_base_contains_expected_articles():
    path = Path(__file__).resolve().parents[1] / "data" / "knowledge_base.md"
    articles = load_articles(path)
    titles = {article["title"] for article in articles}
    assert "Resetting your password" in titles
    assert "Refund eligibility" in titles
    assert len(articles) >= 5
