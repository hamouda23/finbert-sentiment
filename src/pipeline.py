import json
import csv
import os
from datetime import datetime
from fetch_rss import fetch_all
from classify import load_model, classify_articles

RESULTS_DIR = os.path.join(os.path.dirname(__file__), "../results")

def save_json(articles, path):
    existing = []
    if os.path.exists(path):
        with open(path, "r") as f:
            existing = json.load(f)
    existing.extend(articles)
    with open(path, "w") as f:
        json.dump(existing, f, indent=2, ensure_ascii=False)

def save_csv(articles, path):
    fieldnames = ["fetched_at", "source", "sentiment", "score", "title", "summary", "link", "published"]
    write_header = not os.path.exists(path)
    with open(path, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if write_header:
            writer.writeheader()
        for a in articles:
            writer.writerow({k: a.get(k, "") for k in fieldnames})

def print_summary(articles):
    counts = {"positive": 0, "negative": 0, "neutral": 0}
    for a in articles:
        counts[a["sentiment"]] += 1
    total = len(articles)
    print("\n=== RÉSUMÉ ===")
    print(f"  Total articles  : {total}")
    print(f"  ✅ Positif      : {counts['positive']} ({counts['positive']*100//total}%)")
    print(f"  ❌ Négatif      : {counts['negative']} ({counts['negative']*100//total}%)")
    print(f"  ➖ Neutre       : {counts['neutral']}  ({counts['neutral']*100//total}%)")

def run():
    os.makedirs(RESULTS_DIR, exist_ok=True)
    date_str = datetime.utcnow().strftime("%Y-%m-%d")
    json_path = os.path.join(RESULTS_DIR, f"sentiment_{date_str}.json")
    csv_path  = os.path.join(RESULTS_DIR, f"sentiment_{date_str}.csv")

    print("=== FinBERT Sentiment Pipeline ===\n")

    print("[1/3] Récupération des flux RSS...")
    articles = fetch_all()
    print(f"      {len(articles)} articles récupérés\n")

    print("[2/3] Classification FinBERT...")
    tokenizer, model, device = load_model()
    articles = classify_articles(articles, tokenizer, model, device)
    print(f"      Classification terminée\n")

    print("[3/3] Sauvegarde des résultats...")
    save_json(articles, json_path)
    save_csv(articles, csv_path)
    print(f"      JSON → {json_path}")
    print(f"      CSV  → {csv_path}")

    print_summary(articles)

if __name__ == "__main__":
    run()
