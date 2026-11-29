from src.rag import KnowledgeRetriever

TEST_CASES = [("I forgot my password. How can I get back in?", "Resetting your password"),("Can I get my money back after buying?", "Refund eligibility"),("Where can I find my receipt?", "Downloading an invoice"),("How do I stop my plan from renewing?", "Subscription cancellation"),("How can I change my account email?", "Updating your account email")]

def main():
    retriever = KnowledgeRetriever()
    hits = 0
    for question, expected in TEST_CASES:
        results = retriever.search(question, top_k=3)
        found = any(item["title"] == expected for item in results)
        hits += int(found)
        print(f"{'PASS' if found else 'FAIL'} | {question}")
        print("  Retrieved:", ", ".join(item["title"] for item in results))
    print(f"\nTop-3 retrieval hit rate: {hits}/{len(TEST_CASES)} ({hits / len(TEST_CASES):.0%})")

if __name__ == "__main__":
    main()
