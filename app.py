import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(layout="wide")

# -------------------------------
# Load Data
# -------------------------------
df = pd.read_csv("gaming_pipeline_data.csv")
df["date"] = pd.to_datetime(df["date"])

# -------------------------------
# Filters
# -------------------------------
st.sidebar.header("Filters")

date_range = st.sidebar.date_input(
    "Date Range",
    [df["date"].min(), df["date"].max()]
)

sources = st.sidebar.multiselect(
    "Traffic Source",
    df["source"].unique(),
    default=df["source"].unique()
)

devices = st.sidebar.multiselect(
    "Device",
    df["device"].unique(),
    default=df["device"].unique()
)

filtered = df[
    (df["date"] >= pd.to_datetime(date_range[0])) &
    (df["date"] <= pd.to_datetime(date_range[1])) &
    (df["source"].isin(sources)) &
    (df["device"].isin(devices))
]

# -------------------------------
# KPI Calculations
# -------------------------------
visits = filtered[filtered["event"] == "visit"]["user_id"].nunique()
views = filtered[filtered["event"] == "view_game"]["user_id"].nunique()
plays = filtered[filtered["event"] == "play_click"]["user_id"].nunique()
starts = filtered[filtered["event"] == "session_start"]["user_id"].nunique()
completes = filtered[filtered["event"] == "session_complete"]["user_id"].nunique()

completion_rate = (completes / starts * 100) if starts else 0

# -------------------------------
# Header
# -------------------------------
st.title("🎮 Gaming Interaction Dashboard")

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Visitors", visits)
c2.metric("Game Views", views)
c3.metric("Play Clicks", plays)
c4.metric("Sessions Started", starts)
c5.metric("Completion Rate", f"{completion_rate:.1f}%")

st.markdown("---")

# -------------------------------
# Funnel
# -------------------------------
st.subheader("Player Journey Funnel")

funnel_df = pd.DataFrame({
    "Stage": ["Visit", "View Game", "Play Click", "Session Start", "Session Complete"],
    "Count": [visits, views, plays, starts, completes]
})

funnel_df["Rate"] = funnel_df["Count"] / funnel_df["Count"].iloc[0] * 100

fig = px.funnel(funnel_df, x="Count", y="Stage", text=funnel_df["Rate"].round(1))
st.plotly_chart(fig, use_container_width=True)

# -------------------------------
# Drop-off
# -------------------------------
st.subheader("Player Drop-off Analysis")

drop = []
stages = funnel_df["Stage"].tolist()
counts = funnel_df["Count"].tolist()

for i in range(len(stages)-1):
    loss = counts[i] - counts[i+1]
    pct = (loss / counts[i] * 100) if counts[i] else 0
    drop.append([f"{stages[i]} → {stages[i+1]}", loss, round(pct,1)])

drop_df = pd.DataFrame(drop, columns=["Stage Transition", "Users Lost", "Drop %"])
st.dataframe(drop_df)

# -------------------------------
# Game Performance
# -------------------------------
st.subheader("Game Performance")

game_perf = filtered.groupby("game").agg(
    plays=("event", lambda x: (x == "play_click").sum()),
    completes=("event", lambda x: (x == "session_complete").sum())
).reset_index()

fig = px.bar(game_perf, x="game", y="completes", color="game")
st.plotly_chart(fig, use_container_width=True)

# -------------------------------
# Source Performance
# -------------------------------
st.subheader("Traffic Source Performance")

source_perf = filtered.groupby("source").agg(
    plays=("event", lambda x: (x == "play_click").sum()),
    completes=("event", lambda x: (x == "session_complete").sum())
).reset_index()

fig = px.bar(source_perf, x="source", y="completes", color="source")
st.plotly_chart(fig, use_container_width=True)

# -------------------------------
# Session Trend
# -------------------------------
st.subheader("Session Completion Trend")

trend = filtered[filtered["event"] == "session_complete"].groupby("date").size().reset_index(name="sessions")

fig = px.line(trend, x="date", y="sessions", markers=True)
st.plotly_chart(fig, use_container_width=True)

# -------------------------------
# Insights
# -------------------------------
st.subheader("Key Insights")

top_game = game_perf.sort_values("completes", ascending=False).iloc[0]
top_source = source_perf.sort_values("completes", ascending=False).iloc[0]
big_drop = drop_df.sort_values("Drop %", ascending=False).iloc[0]

st.write(f"🔥 Most engaging game: {top_game['game']}")
st.write(f"📈 Best traffic source: {top_source['source']}")
st.write(f"⚠️ Biggest drop at: {big_drop['Stage Transition']} ({big_drop['Drop %']}%)")

st.markdown("---")

# -------------------------------
# Raw Data
# -------------------------------
st.subheader("Raw Data")
st.dataframe(filtered)