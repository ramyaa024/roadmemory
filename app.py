import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

BASE = Path(
    r"D:\road safety\imptc_samples\0002_20230523_111106"
)

st.set_page_config(
    page_title="ROADMEMORY",
    page_icon="🚦",
    layout="wide"
)

df = pd.read_csv(BASE / "clustered_conflicts.csv")

st.title("🚦 ROADMEMORY")
st.subheader("Adaptive Conflict Memory for Vulnerable Road Users")
st.caption("Exploratory traffic conflict analysis")

# Metrics
c1, c2, c3, c4 = st.columns(4)

c1.metric("Candidate observations", "3,216")
c2.metric("Vehicle-VRU fingerprints", len(df))
c3.metric("Discovered clusters", df[df.cluster != -1]["cluster"].nunique())
c4.metric("Noise fingerprints", (df.cluster == -1).sum())

st.divider()

# Cluster distribution
st.subheader("Conflict Pattern Clusters")

cluster_counts = (
    df[df["cluster"] != -1]["cluster"]
    .value_counts()
    .sort_index()
    .rename_axis("Cluster")
    .reset_index(name="Fingerprints")
)

fig = px.bar(
    cluster_counts,
    x="Cluster",
    y="Fingerprints",
    color="Cluster",
    title="Fingerprints in each cluster"
)

st.plotly_chart(fig, use_container_width=True)

# Cluster characteristics
st.subheader("Cluster Characteristics")

features = [
    "observation_count",
    "min_distance",
    "avg_distance",
    "avg_vehicle_speed",
    "avg_vru_speed"
]

summary = (
    df[df["cluster"] != -1]
    .groupby("cluster")[features]
    .mean()
    .round(2)
)

st.dataframe(summary, use_container_width=True)

# Road user distribution
st.subheader("Road User Distribution")

user_counts = pd.crosstab(
    df["cluster"].astype(str),
    df["vru_class"]
)

st.dataframe(user_counts, use_container_width=True)

# Fingerprint explorer
st.subheader("Conflict Fingerprint Explorer")

selected_class = st.selectbox(
    "Select road user",
    ["All", "person", "motorcycle"]
)

filtered = df.copy()

if selected_class != "All":
    filtered = filtered[
        filtered["vru_class"] == selected_class
    ]

st.dataframe(filtered, use_container_width=True)

st.caption(
    "Note: These results represent proximity-based candidate interactions, "
    "not verified near-misses or crash probabilities."
)