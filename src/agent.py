import json
import os
from datetime import datetime
from langchain_ollama import OllamaLLM
from langchain_core.prompts import PromptTemplate

RESULTS_DIR = os.path.join(os.path.dirname(__file__), "../results")
OLLAMA_MODEL = "qwen3:latest"

def load_latest_results():
    files = sorted([f for f in os.listdir(RESULTS_DIR) if f.endswith(".json")], reverse=True)
    if not files:
        return []
    with open(os.path.join(RESULTS_DIR, files[0])) as f:
        return json.load(f)

def build_summary(articles):
    counts = {"positive": 0, "negative": 0, "neutral": 0}
    for a in articles:
        counts[a["sentiment"]] += 1

    top_positive = [a for a in articles if a["sentiment"] == "positive"][:3]
    top_negative = [a for a in articles if a["sentiment"] == "negative"][:3]

    summary = f"""
Date : {datetime.utcnow().strftime('%Y-%m-%d')}
Total articles analysés : {len(articles)}
Positif : {counts['positive']} | Négatif : {counts['negative']} | Neutre : {counts['neutral']}

Top news positives :
{chr(10).join(f"- {a['title']} (score: {a['score']})" for a in top_positive)}

Top news négatives :
{chr(10).join(f"- {a['title']} (score: {a['score']})" for a in top_negative)}
"""
    return summary.strip()

PROMPT = PromptTemplate(
    input_variables=["data", "question"],
    template="""Tu es un analyste financier expert. Voici les données de sentiment financier du jour :

{data}

Question : {question}

Réponds en français, de façon concise et professionnelle."""
)

def ask(question, articles=None):
    if articles is None:
        articles = load_latest_results()
    if not articles:
        return "Aucune donnée disponible. Lance d'abord : python src/pipeline.py"

    data = build_summary(articles)
    llm = OllamaLLM(model=OLLAMA_MODEL)
    chain = PROMPT | llm
    return chain.invoke({"data": data, "question": question})

if __name__ == "__main__":
    print("=== Agent Analyste Financier (qwen3 local) ===\n")
    articles = load_latest_results()
    if not articles:
        print("Aucune donnée. Lance d'abord : python src/pipeline.py")
        exit()

    questions = [
        "Quel est le sentiment dominant du marché aujourd'hui ?",
        "Quels sont les signaux d'alarme à surveiller ?",
        "Donne un résumé exécutif en 3 points.",
    ]

    for q in questions:
        print(f"Q: {q}")
        print(f"R: {ask(q, articles)}")
        print()
