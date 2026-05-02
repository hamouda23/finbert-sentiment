import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import json
import os
from datetime import datetime

RESULTS_DIR = os.path.join(os.path.dirname(__file__), "../results")

COLORS = {
    "positive": "#3fb950",
    "negative": "#f85149",
    "neutral":  "#8b949e",
}

st.set_page_config(
    page_title="FinBERT Sentiment",
    page_icon="📈",
    layout="wide"
)

st.title("📈 FinBERT — Sentiment Financier")
st.caption("Analyse en temps réel des flux RSS Yahoo Finance · CNBC · MarketWatch")

# --- Chargement des données ---
@st.cache_data(ttl=60)
def load_data():
    all_articles = []
    for fname in sorted(os.listdir(RESULTS_DIR), reverse=True):
        if fname.endswith(".json"):
            with open(os.path.join(RESULTS_DIR, fname)) as f:
                all_articles.extend(json.load(f))
    if not all_articles:
        return pd.DataFrame()
    df = pd.DataFrame(all_articles)
    df["fetched_at"] = pd.to_datetime(df["fetched_at"])
    df = df.drop_duplicates(subset=["title"])
    df = df.sort_values("fetched_at", ascending=False)
    return df

df = load_data()

if df.empty:
    st.warning("Aucune donnée. Lance d'abord : `python src/pipeline.py`")
    st.stop()

# --- Sidebar filtres ---
st.sidebar.header("🔍 Filtres")

sources    = ["Tous"] + sorted(df["source"].unique().tolist())
sentiments = ["Tous", "positive", "negative", "neutral"]

source_filter    = st.sidebar.selectbox("Source", sources)
sentiment_filter = st.sidebar.selectbox("Sentiment", sentiments)
score_min        = st.sidebar.slider("Score minimum", 0.0, 1.0, 0.5, 0.01)

filtered = df.copy()
if source_filter != "Tous":
    filtered = filtered[filtered["source"] == source_filter]
if sentiment_filter != "Tous":
    filtered = filtered[filtered["sentiment"] == sentiment_filter]
filtered = filtered[filtered["score"] >= score_min]

st.sidebar.markdown(f"**{len(filtered)} articles** affichés")

# --- Métriques ---
col1, col2, col3, col4 = st.columns(4)
counts = df["sentiment"].value_counts()

col1.metric("Total articles", len(df))
col2.metric("✅ Positif",  counts.get("positive", 0),
            f"{counts.get('positive',0)*100//len(df)}%")
col3.metric("❌ Négatif",  counts.get("negative", 0),
            f"{counts.get('negative',0)*100//len(df)}%")
col4.metric("➖ Neutre",   counts.get("neutral", 0),
            f"{counts.get('neutral',0)*100//len(df)}%")

st.divider()

# --- Graphiques ---
col_left, col_right = st.columns(2)

with col_left:
    st.subheader("Répartition des sentiments")
    pie_data = df["sentiment"].value_counts().reset_index()
    pie_data.columns = ["sentiment", "count"]
    fig_pie = px.pie(
        pie_data, values="count", names="sentiment",
        color="sentiment",
        color_discrete_map=COLORS,
        hole=0.4
    )
    fig_pie.update_traces(textinfo="percent+label")
    fig_pie.update_layout(showlegend=False, margin=dict(t=20, b=20))
    st.plotly_chart(fig_pie, use_container_width=True)

with col_right:
    st.subheader("Sentiments par source")
    src_data = df.groupby(["source", "sentiment"]).size().reset_index(name="count")
    fig_bar = px.bar(
        src_data, x="source", y="count", color="sentiment",
        color_discrete_map=COLORS, barmode="stack"
    )
    fig_bar.update_layout(margin=dict(t=20, b=20), legend_title="Sentiment")
    st.plotly_chart(fig_bar, use_container_width=True)

st.divider()

# --- Tableau articles ---
st.subheader(f"📰 Articles ({len(filtered)})")

for _, row in filtered.head(50).iterrows():
    color  = COLORS[row["sentiment"]]
    emoji  = {"positive": "✅", "negative": "❌", "neutral": "➖"}[row["sentiment"]]
    border = f"border-left: 4px solid {color}; padding: 8px 16px; margin-bottom: 8px; background: #161b22; border-radius: 4px;"

    st.markdown(f"""
    <div style="{border}">
        <span style="color:{color}; font-weight:700;">{emoji} {row['sentiment'].upper()}</span>
        <span style="color:#8b949e; font-size:0.8rem; margin-left:10px;">score: {row['score']:.2f} · {row['source']}</span>
        <br>
        <span style="font-size:0.95rem;">{row['title']}</span>
    </div>
    """, unsafe_allow_html=True)
