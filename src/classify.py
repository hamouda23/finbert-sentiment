import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch.nn.functional as F

MODEL_NAME = "ProsusAI/finbert"
LABELS = ["positive", "negative", "neutral"]

def load_model():
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"[FinBERT] Chargement sur {device.upper()}...")
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    model = AutoModelForSequenceClassification.from_pretrained(MODEL_NAME, use_safetensors=True)
    model.to(device)
    model.eval()
    print(f"[FinBERT] Modèle prêt.")
    return tokenizer, model, device

def classify_text(text, tokenizer, model, device, max_length=512):
    inputs = tokenizer(
        text,
        return_tensors="pt",
        truncation=True,
        max_length=max_length,
        padding=True
    ).to(device)

    with torch.no_grad():
        outputs = model(**inputs)

    probs = F.softmax(outputs.logits, dim=-1)[0]
    idx   = torch.argmax(probs).item()
    return {
        "label": LABELS[idx],
        "score": round(probs[idx].item(), 4),
        "scores": {
            "positive": round(probs[0].item(), 4),
            "negative": round(probs[1].item(), 4),
            "neutral":  round(probs[2].item(), 4),
        }
    }

def classify_articles(articles, tokenizer, model, device):
    results = []
    for i, article in enumerate(articles):
        # on combine titre + résumé pour plus de contexte
        text = article["title"]
        if article.get("summary"):
            text += " " + article["summary"]

        sentiment = classify_text(text, tokenizer, model, device)
        article["sentiment"] = sentiment["label"]
        article["score"]     = sentiment["score"]
        article["scores"]    = sentiment["scores"]
        results.append(article)

        if (i + 1) % 10 == 0:
            print(f"  {i + 1}/{len(articles)} articles classifiés...")

    return results

if __name__ == "__main__":
    from fetch_rss import fetch_all

    articles = fetch_all()
    print(f"\n{len(articles)} articles récupérés. Lancement classification...\n")

    tokenizer, model, device = load_model()
    results = classify_articles(articles, tokenizer, model, device)

    print(f"\n=== Résultats (5 premiers) ===")
    for a in results[:5]:
        print(f"\n[{a['sentiment'].upper():8}] score={a['score']:.2f} | {a['source']}")
        print(f"  {a['title']}")
