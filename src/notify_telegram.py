import json
import os
import requests
from datetime import datetime

BOT_TOKEN = "8692829207:AAFlApOKVPxKQ1HKWhZnGBBMtcP0b4VJ8PI"
CHAT_ID   = "5517161958"
RESULTS_DIR = os.path.join(os.path.dirname(__file__), "../results")

def load_latest():
    files = sorted([f for f in os.listdir(RESULTS_DIR) if f.endswith(".json")], reverse=True)
    if not files:
        return []
    with open(os.path.join(RESULTS_DIR, files[0])) as f:
        return json.load(f)

def send(message):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    requests.post(url, json={"chat_id": CHAT_ID, "text": message, "parse_mode": "HTML"})

def build_message(articles):
    counts = {"positive": 0, "negative": 0, "neutral": 0}
    for a in articles:
        counts[a["sentiment"]] += 1
    total = len(articles)

    top_pos = sorted([a for a in articles if a["sentiment"] == "positive"], key=lambda x: x["score"], reverse=True)[:3]
    top_neg = sorted([a for a in articles if a["sentiment"] == "negative"], key=lambda x: x["score"], reverse=True)[:3]

    msg = f"📊 <b>Sentiment Financier — {datetime.utcnow().strftime('%Y-%m-%d %H:%M')} UTC</b>\n\n"
    msg += f"✅ Positif : {counts['positive']} ({counts['positive']*100//total}%)\n"
    msg += f"❌ Négatif : {counts['negative']} ({counts['negative']*100//total}%)\n"
    msg += f"➖ Neutre  : {counts['neutral']} ({counts['neutral']*100//total}%)\n"
    msg += f"📰 Total   : {total} articles\n\n"

    if top_pos:
        msg += "🔥 <b>Top positives :</b>\n"
        for a in top_pos:
            msg += f"• {a['title'][:80]} ({a['score']:.2f})\n"
        msg += "\n"

    if top_neg:
        msg += "⚠️ <b>Top négatives :</b>\n"
        for a in top_neg:
            msg += f"• {a['title'][:80]} ({a['score']:.2f})\n"

    msg += f"\n🖥️ Dashboard : http://10.130.1.226:8501"
    return msg

if __name__ == "__main__":
    articles = load_latest()
    if not articles:
        send("⚠️ FinBERT : aucune donnée disponible.")
    else:
        send(build_message(articles))
        print("Notification Telegram envoyée.")
