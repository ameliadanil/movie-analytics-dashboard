import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Movie Analytics Dashboard", page_icon="🎬", layout="wide")

DATA_PATH = "data/movies.csv"

st.markdown("""
<style>
.main-title {font-size: 46px; font-weight: 800; margin-bottom: 0px;}
.subtitle {font-size: 16px; color: #9aa0a6; margin-bottom: 22px;}
.block-container {padding-top: 2rem;}
</style>
""", unsafe_allow_html=True)

@st.cache_data(show_spinner=False)
def load_data():
    return pd.read_csv(DATA_PATH)

@st.cache_data(show_spinner=False)
def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]

    # Czyszczenie i przygotowanie danych
    df = df.drop_duplicates()
    text_cols = ["title", "genre", "studio"]
    for col in text_cols:
        df[col] = df[col].astype(str).str.strip()
        df[col] = df[col].replace({"": np.nan, "nan": np.nan})

    numeric_cols = [
        "year", "audience_score", "critic_score", "runtime_min",
        "budget_mln_usd", "worldwide_gross_mln_usd", "votes_thousands"
    ]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df["genre"] = df["genre"].fillna("Unknown")
    df["studio"] = df["studio"].fillna("Unknown")
    df = df.dropna(subset=["title", "year", "audience_score", "critic_score", "worldwide_gross_mln_usd"])

    df["year"] = df["year"].astype(int)
    df["profit_mln_usd"] = df["worldwide_gross_mln_usd"] - df["budget_mln_usd"]
    df["roi"] = np.where(df["budget_mln_usd"] > 0, df["worldwide_gross_mln_usd"] / df["budget_mln_usd"], np.nan)
    df["score_difference"] = df["audience_score"] - df["critic_score"]
    df["decade"] = (df["year"] // 10 * 10).astype(str) + "s"
    df["rating_group"] = pd.cut(
        df["audience_score"],
        bins=[0, 60, 75, 85, 100],
        labels=["niska", "średnia", "dobra", "bardzo dobra"],
        include_lowest=True,
    )
    df["gross_group"] = pd.cut(
        df["worldwide_gross_mln_usd"],
        bins=[0, 100, 500, 1000, 2000, np.inf],
        labels=["0-100 mln", "100-500 mln", "500 mln-1 mld", "1-2 mld", "2+ mld"],
        include_lowest=True,
    )
    return df

raw_df = load_data()
df = clean_data(raw_df)

st.markdown('<div class="main-title">🎬 Movie Analytics Dashboard</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">Analiza popularności, ocen i wyników finansowych filmów na podstawie lokalnego pliku CSV z realnymi danymi filmowymi.</div>', unsafe_allow_html=True)

st.sidebar.header("🎛️ Filtry")
min_year, max_year = int(df["year"].min()), int(df["year"].max())
year_range = st.sidebar.slider("Zakres lat", min_year, max_year, (min_year, max_year))

all_genres = sorted(df["genre"].dropna().unique())
selected_genres = st.sidebar.multiselect("Gatunek", all_genres, default=all_genres)

all_studios = sorted(df["studio"].dropna().unique())
selected_studios = st.sidebar.multiselect("Studio", all_studios, default=all_studios)

min_audience = st.sidebar.slider("Minimalna ocena widzów", 0, 100, 0)
min_gross = st.sidebar.slider("Minimalny przychód globalny (mln USD)", 0, int(df["worldwide_gross_mln_usd"].max()), 0, step=50)
search_title = st.sidebar.text_input("Szukaj po tytule")

filtered = df[
    df["year"].between(year_range[0], year_range[1])
    & df["genre"].isin(selected_genres)
    & df["studio"].isin(selected_studios)
    & (df["audience_score"] >= min_audience)
    & (df["worldwide_gross_mln_usd"] >= min_gross)
].copy()

if search_title:
    filtered = filtered[filtered["title"].str.contains(search_title, case=False, na=False)]

st.subheader("📌 Podsumowanie po filtrach")
col1, col2, col3, col4 = st.columns(4)
col1.metric("Liczba filmów", f"{len(filtered)}")
col2.metric("Śr. ocena widzów", f"{filtered['audience_score'].mean():.1f}%" if not filtered.empty else "-")
col3.metric("Śr. przychód", f"{filtered['worldwide_gross_mln_usd'].mean():.0f} mln $" if not filtered.empty else "-")
col4.metric("Śr. zysk", f"{filtered['profit_mln_usd'].mean():.0f} mln $" if not filtered.empty else "-")

if filtered.empty:
    st.warning("Brak danych dla wybranych filtrów. Zmień ustawienia w sidebarze.")
    st.stop()

tab1, tab2, tab3, tab4 = st.tabs(["📈 Overview", "🎭 Gatunki i studia", "🔥 Korelacje", "📋 Dane"])

with tab1:
    c1, c2 = st.columns(2)
    by_year = filtered.groupby("year", as_index=False).agg(
        liczba_filmow=("title", "count"),
        srednia_ocena=("audience_score", "mean"),
        sredni_przychod=("worldwide_gross_mln_usd", "mean"),
    )
    fig_line = px.line(by_year, x="year", y="srednia_ocena", markers=True,
                       title="Średnia ocena widzów w czasie",
                       labels={"year": "Rok", "srednia_ocena": "Ocena widzów (%)"})
    c1.plotly_chart(fig_line, use_container_width=True)

    fig_hist = px.histogram(filtered, x="audience_score", nbins=20,
                            title="Histogram ocen widzów",
                            labels={"audience_score": "Ocena widzów (%)"})
    c2.plotly_chart(fig_hist, use_container_width=True)

    c3, c4 = st.columns(2)
    fig_scatter = px.scatter(filtered, x="critic_score", y="audience_score",
                             size="worldwide_gross_mln_usd", color="genre",
                             hover_name="title",
                             title="Oceny krytyków vs oceny widzów",
                             labels={"critic_score": "Ocena krytyków (%)", "audience_score": "Ocena widzów (%)",
                                     "worldwide_gross_mln_usd": "Przychód globalny (mln $)"})
    c3.plotly_chart(fig_scatter, use_container_width=True)

    top_profit = filtered.sort_values("profit_mln_usd", ascending=False).head(10)
    fig_top_profit = px.bar(top_profit, x="profit_mln_usd", y="title", color="genre", orientation="h",
                            title="Top 10 filmów według zysku",
                            labels={"profit_mln_usd": "Zysk (mln $)", "title": "Film"})
    fig_top_profit.update_layout(yaxis={"categoryorder": "total ascending"})
    c4.plotly_chart(fig_top_profit, use_container_width=True)

with tab2:
    c1, c2 = st.columns(2)
    genre_count = filtered["genre"].value_counts().reset_index()
    genre_count.columns = ["genre", "liczba_filmow"]
    fig_bar = px.bar(genre_count, x="genre", y="liczba_filmow",
                     title="Liczba filmów według gatunku",
                     labels={"genre": "Gatunek", "liczba_filmow": "Liczba filmów"})
    c1.plotly_chart(fig_bar, use_container_width=True)

    fig_box = px.box(filtered, x="genre", y="audience_score", points="all",
                     title="Boxplot ocen widzów według gatunku",
                     labels={"genre": "Gatunek", "audience_score": "Ocena widzów (%)"})
    c2.plotly_chart(fig_box, use_container_width=True)

    c3, c4 = st.columns(2)
    studio_gross = filtered.groupby("studio", as_index=False)["worldwide_gross_mln_usd"].sum().sort_values("worldwide_gross_mln_usd", ascending=False).head(12)
    fig_studio = px.bar(studio_gross, x="worldwide_gross_mln_usd", y="studio", orientation="h",
                        title="Studia z najwyższym łącznym przychodem",
                        labels={"worldwide_gross_mln_usd": "Przychód łączny (mln $)", "studio": "Studio"})
    fig_studio.update_layout(yaxis={"categoryorder": "total ascending"})
    c3.plotly_chart(fig_studio, use_container_width=True)

    gross_group = filtered["gross_group"].value_counts().reset_index()
    gross_group.columns = ["gross_group", "liczba_filmow"]
    fig_pie = px.pie(gross_group, names="gross_group", values="liczba_filmow",
                     title="Udział filmów według kategorii przychodu")
    c4.plotly_chart(fig_pie, use_container_width=True)

with tab3:
    numeric_cols = ["audience_score", "critic_score", "runtime_min", "budget_mln_usd", "worldwide_gross_mln_usd", "profit_mln_usd", "roi", "votes_thousands"]
    corr = filtered[numeric_cols].corr(numeric_only=True)
    fig_heatmap = px.imshow(corr, text_auto=True, aspect="auto", title="Heatmapa korelacji zmiennych liczbowych")
    st.plotly_chart(fig_heatmap, use_container_width=True)

    st.markdown("### Największe różnice między widzami i krytykami")
    diff = filtered.reindex(filtered["score_difference"].abs().sort_values(ascending=False).index).head(10)
    fig_diff = px.bar(diff, x="score_difference", y="title", color="genre", orientation="h",
                      title="Różnica: ocena widzów minus ocena krytyków",
                      labels={"score_difference": "Różnica punktów procentowych", "title": "Film"})
    fig_diff.update_layout(yaxis={"categoryorder": "total ascending"})
    st.plotly_chart(fig_diff, use_container_width=True)

with tab4:
    st.markdown("### Dane po czyszczeniu i zastosowaniu filtrów")
    visible_cols = ["title", "year", "genre", "studio", "audience_score", "critic_score", "runtime_min", "budget_mln_usd", "worldwide_gross_mln_usd", "profit_mln_usd", "roi", "votes_thousands", "decade", "rating_group", "gross_group"]
    st.dataframe(filtered[visible_cols].sort_values("worldwide_gross_mln_usd", ascending=False), use_container_width=True)

    csv = filtered.to_csv(index=False).encode("utf-8")
    st.download_button("Pobierz przefiltrowane dane jako CSV", csv, "filtered_movies.csv", "text/csv")

st.markdown("---")
st.caption("Projekt Streamlit: dane lokalne CSV, czyszczenie pandas, filtry, KPI oraz różne typy wykresów Plotly.")
