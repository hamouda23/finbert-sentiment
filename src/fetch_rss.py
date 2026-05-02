import feedparser
import requests
from datetime import datetime
from bs4 import BeautifulSoup

FEEDS = {
    "yahoo_finance": "https://finance.yahoo.com/news/rssindex",
    "cnbc":          "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=100003114",
    "marketwatch":   "http://feeds.marketwatch.com/marketwatch/topstories/",
}

HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36"
}

def clean_html(text):
    if not text:
        return ""
    return BeautifulSoup(text, "html.parser").get_text(separator=" ").strip()

def fetch_feed(source, url):
    articles = []
    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
        feed = feedparser.parse(response.content)
        for entry in feed.entries:
            title    = clean_html(entry.get("title", ""))
            summary  = clean_html(entry.get("summary", entry.get("description", "")))
            link     = entry.get("link", "")
            published = entry.get("published", datetime.utcnow().isoformat())

            if not title:
                continue

            articles.append({
                "source":     source,
                "title":      title,
                "summary":    summary[:500],
                "link":       link,
                "published":  published,
                "fetched_at": datetime.utcnow().isoformat(),
            })
    except Exception as e:
        print(f"[ERREUR] {source}: {e}")
    return articles

def fetch_all():
    all_articles = []
    for source, url in FEEDS.items():
        articles = fetch_feed(source, url)
        print(f"[{source}] {len(articles)} articles récupérés")
        all_articles.extend(articles)
    return all_articles

if __name__ == "__main__":
    articles = fetch_all()
    print(f"\nTotal : {len(articles)} articles")
    for a in articles[:3]:
        print(f"\n--- {a['source']} ---")
        print(f"Titre   : {a['title']}")
        print(f"Résumé  : {a['summary'][:120]}...")
