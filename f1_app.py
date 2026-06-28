import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# ─── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(page_title="F1 Dashboard", layout="wide", page_icon="🏎️")

# ─── Red theme CSS ─────────────────────────────────────────────────────────────
st.markdown("""
<style>
    /* Main background */
    .stApp { background-color: #1a0000; }

    /* Sidebar */
    [data-testid="stSidebar"] { background-color: #2d0000; }
    [data-testid="stSidebar"] * { color: #ff4444 !important; }

    /* All text */
    html, body, [class*="css"] { color: #ff6666; }

    /* Title */
    h1, h2, h3 { color: #ff1a1a !important; }

    /* Metrics */
    [data-testid="stMetric"] {
        background-color: #2d0000;
        border: 1px solid #cc0000;
        border-radius: 8px;
        padding: 12px;
    }
    [data-testid="stMetricValue"] { color: #ff1a1a !important; font-size: 2rem !important; }
    [data-testid="stMetricLabel"] { color: #ff6666 !important; }

    /* Divider */
    hr { border-color: #cc0000; }

    /* Multiselect / select tags */
    .stMultiSelect span { background-color: #8b0000 !important; color: white !important; }

    /* Slider */
    [data-testid="stSlider"] div[role="slider"] { background-color: #cc0000 !important; }
</style>
""", unsafe_allow_html=True)

# ─── Red colour palette for charts ────────────────────────────────────────────
RED_PALETTE = [
    "#FF0000", "#CC0000", "#990000", "#FF3333", "#FF6666",
    "#E60000", "#B20000", "#FF1A1A", "#800000", "#FF4D4D"
]

# ─── Load data ─────────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    df = pd.read_csv("f1_dataset.csv")
    df["season"] = df["season"].astype(int)
    return df

df = load_data()

# ─── Header ────────────────────────────────────────────────────────────────────
st.markdown("<h1 style='text-align:center;'>🏎️ Formula 1 Race Dashboard</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center; color:#ff6666;'>Race results · 2019 – 2024</p>", unsafe_allow_html=True)

# ─── Sidebar filters ───────────────────────────────────────────────────────────
st.sidebar.markdown("## 🔧 Filters")

# Filter 1 – Year
all_seasons = sorted(df["season"].unique())
selected_seasons = st.sidebar.multiselect(
    "📅 Select Season(s)",
    options=all_seasons,
    default=all_seasons,
)

# Filter 2 – Track
all_tracks = sorted(df["Track"].unique())
selected_tracks = st.sidebar.multiselect(
    "🏁 Select Track(s)",
    options=all_tracks,
    default=all_tracks,
)

# ─── Apply filters ─────────────────────────────────────────────────────────────
filtered = df[
    df["season"].isin(selected_seasons) &
    df["Track"].isin(selected_tracks)
]

if filtered.empty:
    st.warning("⚠️ No data for the selected filters. Please adjust your selection.")
    st.stop()

# ─── KPI row ───────────────────────────────────────────────────────────────────
k1, k2, k3, k4 = st.columns(4)
k1.metric("🏁 Total Races", filtered["Track"].nunique())
k2.metric("🏆 Unique Winners", filtered[filtered["Position"] == "1"]["Driver"].nunique())
k3.metric("🚗 Drivers", filtered["Driver"].nunique())
k4.metric("🏢 Teams", filtered["Team"].nunique())

st.divider()

# ─── Chart layout ──────────────────────────────────────────────────────────────
top_col, pie_col = st.columns(2)

# ── Bar chart: drivers who reached Top 3 most often (top 5 drivers) ────────────
with top_col:
    st.markdown("### 🥇 Top 5 Drivers — Podium Appearances")
    top3 = (
        filtered[filtered["Position"].isin(["1", "2", "3"])]
        ["Driver"]
        .value_counts()
        .head(5)
        .reset_index()
    )
    top3.columns = ["Driver", "Podiums"]

    fig_bar = px.bar(
        top3,
        x="Driver",
        y="Podiums",
        color="Driver",
        color_discrete_sequence=RED_PALETTE,
        text="Podiums",
    )
    fig_bar.update_traces(textposition="outside")
    fig_bar.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="#1a0000",
        font_color="#ff6666",
        showlegend=False,
        xaxis=dict(gridcolor="#4d0000"),
        yaxis=dict(gridcolor="#4d0000"),
    )
    st.plotly_chart(fig_bar, use_container_width=True)

# ── Pie chart: top 5 teams in podium positions ─────────────────────────────────
with pie_col:
    st.markdown("### 🏢 Podium Share — Top 5 Teams")
    top3_teams = (
        filtered[filtered["Position"].isin(["1", "2", "3"])]
        ["Team"]
        .value_counts()
        .head(5)
        .reset_index()
    )
    top3_teams.columns = ["Team", "Count"]

    fig_pie = px.pie(
        top3_teams,
        names="Team",
        values="Count",
        color_discrete_sequence=RED_PALETTE,
        hole=0.35,
    )
    fig_pie.update_traces(textfont_color="white")
    fig_pie.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        font_color="#ff6666",
        legend=dict(font=dict(color="#ff6666")),
    )
    st.plotly_chart(fig_pie, use_container_width=True)

# ── Box plot: points distribution by team (outlier detection) ──────────────────
st.markdown("### 📦 Points Distribution by Team (Outliers)")

# Keep only teams with enough entries so the box is meaningful
team_counts = filtered.groupby("Team").size()
active_teams = team_counts[team_counts >= 5].index
box_df = filtered[filtered["Team"].isin(active_teams)].copy()

# Order teams by median points descending
order = (
    box_df.groupby("Team")["Points"]
    .median()
    .sort_values(ascending=False)
    .index.tolist()
)

fig_box = px.box(
    box_df,
    x="Team",
    y="Points",
    color="Team",
    color_discrete_sequence=RED_PALETTE * 3,   # repeat palette for many teams
    category_orders={"Team": order},
    points="outliers",
)
fig_box.update_layout(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="#1a0000",
    font_color="#ff6666",
    showlegend=False,
    xaxis=dict(tickangle=-40, gridcolor="#4d0000"),
    yaxis=dict(gridcolor="#4d0000"),
    height=480,
)
st.plotly_chart(fig_box, use_container_width=True)

# ─── Raw data expander ─────────────────────────────────────────────────────────
with st.expander("📋 View Filtered Raw Data"):
    st.dataframe(filtered, use_container_width=True)
