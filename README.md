# FinBERT Sentiment — Analyse de Sentiment Financier

Analyse automatique du sentiment de news financières en temps réel à partir de flux RSS, classifiées par le modèle **FinBERT** (ProsusAI) en local.

## Fonctionnement

```
RSS Feeds (Yahoo Finance · CNBC · MarketWatch)
        ↓
   fetch_rss.py  — récupération titres + résumés
        ↓
   classify.py   — FinBERT (GPU) → positif / négatif / neutre
        ↓
   pipeline.py   — sauvegarde JSON + CSV
        ↓
   dashboard.py  — visualisation Streamlit
```

## Prérequis

- Python 3.10
- GPU NVIDIA recommandé (fonctionne aussi sur CPU)
- CUDA 12.x (optionnel)

## Installation

```bash
pip install -r requirements.txt
```

## Utilisation

### 1. Lancer le pipeline complet (fetch + classify + sauvegarde)

```bash
python src/pipeline.py
```

### 2. Lancer le dashboard

```bash
streamlit run src/dashboard.py --server.address 0.0.0.0 --server.port 8501
```

Accès : `http://localhost:8501`

## Sources RSS

| Source | Feed |
|--------|------|
| Yahoo Finance | `finance.yahoo.com/news/rssindex` |
| CNBC | `cnbc.com` RSS Finance |
| MarketWatch | `feeds.marketwatch.com/marketwatch/topstories` |

## Résultats

Les résultats sont sauvegardés dans `results/` :

```
results/
├── sentiment_YYYY-MM-DD.json   ← format JSON (append par run)
└── sentiment_YYYY-MM-DD.csv    ← format CSV  (append par run)
```

Chaque article contient :

| Champ | Description |
|-------|-------------|
| `title` | Titre de l'article |
| `summary` | Résumé (max 500 caractères) |
| `source` | Source RSS |
| `sentiment` | `positive` / `negative` / `neutral` |
| `score` | Score de confiance (0 à 1) |
| `scores` | Scores détaillés pour les 3 labels |
| `published` | Date de publication |
| `fetched_at` | Date de récupération |

## Modèle

**ProsusAI/finbert** — BERT fine-tuné sur corpus financier (Reuters, Bloomberg, rapports annuels).  
Téléchargement automatique depuis HuggingFace (~440 MB) au premier lancement.

## Structure du projet

```
finbert-sentiment/
├── src/
│   ├── fetch_rss.py     # Récupération flux RSS
│   ├── classify.py      # Classification FinBERT
│   ├── pipeline.py      # Pipeline complet
│   └── dashboard.py     # Dashboard Streamlit
├── results/             # Résultats JSON + CSV
├── requirements.txt
└── README.md
```
