import csv
from pathlib import Path

OUT = Path("data/test_cases.csv")
TOPICS = [
    ("refund", "What is the refund window?", "Refunds can be requested within 30 days of purchase.", ["30 days", "refund"]),
    ("shipping", "How long does standard shipping take?", "Standard shipping takes 3 to 5 business days.", ["3 to 5 business days", "shipping"]),
    ("password", "How can I reset my password?", "Use the Forgot Password link on the sign-in page.", ["Forgot Password", "sign-in"]),
    ("warranty", "How long is the product warranty?", "The product includes a one-year limited warranty.", ["one-year", "warranty"]),
    ("support", "How do I contact support?", "Contact support through the Help Center contact form.", ["Help Center", "contact form"]),
    ("cancellation", "Can I cancel an order after it ships?", "Shipped orders cannot be cancelled; request a return after delivery.", ["cannot be cancelled", "return"]),
    ("tracking", "Where can I track my order?", "Open Orders in your account and select Track Package.", ["Orders", "Track Package"]),
    ("billing", "When is my invoice available?", "Your invoice is available in the Billing section after payment.", ["Billing", "payment"]),
    ("exchange", "Can I exchange an item?", "Exchanges are available within 30 days for unused items.", ["30 days", "unused"]),
    ("unknown", "Can you guarantee delivery tomorrow?", "The supplied policy does not guarantee next-day delivery.", ["does not guarantee", "delivery"]),
]

def main():
    rows = []
    for i in range(120):
        topic, question, context, keywords = TOPICS[i % len(TOPICS)]
        rows.append({
            "case_id": f"TC{i+1:03d}",
            "category": topic,
            "question": question,
            "context": context,
            "expected_keywords": "|".join(keywords),
            "required_instruction": "Answer using only the supplied context; do not invent facts."
        })
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} test cases to {OUT}")

if __name__ == "__main__":
    main()
