
from pathlib import Path
import sqlite3

import pandas as pd
import plotly.express as px
import streamlit as st


# --------------------------------------------------
# 1. PATHS AND PAGE SETTINGS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

RANKED_FILE = BASE_DIR / "ranked_interactions.csv"
EPISODES_FILE = BASE_DIR / "interaction_episodes.csv"
CANDIDATES_FILE = BASE_DIR / "candidate_interactions.csv"
SAFETY_FILE = BASE_DIR / "safety_metrics.csv"
DATABASE_FILE = BASE_DIR / "roadmemory.db"

st.set_page_config(
    page_title="ROADMEMORY",
    page_icon="🚦",
    layout="wide"
)


# --------------------------------------------------
# 2. PAGE DESIGN
# --------------------------------------------------

st.markdown("""
<style>
    .stApp {
        background-color: #0b1220;
        color: #e5e7eb;
    }

    [data-testid="stSidebar"] {
        background-color: #111c30;
    }

    h1, h2, h3 {
        color: #e5e7eb;
    }

    [data-testid="stMetric"] {
        background-color: #17243a;
        border: 1px solid #263852;
        padding: 16px;
        border-radius: 10px;
    }

    [data-testid="stMetricValue"] {
        color: #60a5fa;
    }

    div[data-testid="stDataFrame"] {
        border: 1px solid #263852;
        border-radius: 8px;
    }
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# 3. LOAD DATA
# --------------------------------------------------

@st.cache_data
def load_csv(path):
    if path.exists():
        return pd.read_csv(path)
    return pd.DataFrame()


@st.cache_data
def load_memory():
    if not DATABASE_FILE.exists():
        return pd.DataFrame()

    try:
        with sqlite3.connect(DATABASE_FILE) as connection:
            return pd.read_sql_query(
                "SELECT * FROM roadmemory_incidents",
                connection
            )
    except Exception:
        return pd.DataFrame()


ranked_df = load_csv(RANKED_FILE)
episodes_df = load_csv(EPISODES_FILE)
candidates_df = load_csv(CANDIDATES_FILE)
safety_df = load_csv(SAFETY_FILE)
memory_df = load_memory()


# --------------------------------------------------
# 4. HELPER FUNCTIONS
# --------------------------------------------------

def find_column(data, possible_names):
    for name in possible_names:
        if name in data.columns:
            return name
    return None


def number_column(data, possible_names):
    column = find_column(data, possible_names)

    if column is None:
        return None

    return pd.to_numeric(data[column], errors="coerce")


def show_missing_files():
    missing = []

    for path in [
        RANKED_FILE,
        EPISODES_FILE,
        CANDIDATES_FILE,
        SAFETY_FILE
    ]:
        if not path.exists():
            missing.append(path.name)

    if missing:
        st.warning(
            "Some output files are missing: "
            + ", ".join(missing)
            + ". Run the corresponding ROADMEMORY scripts first."
        )


def format_number(value, digits=2):
    if pd.isna(value):
        return "N/A"
    return f"{value:.{digits}f}"


# --------------------------------------------------
# 5. SIDEBAR NAVIGATION
# --------------------------------------------------

st.sidebar.title("🚦 ROADMEMORY")
st.sidebar.caption("Adaptive road-interaction analytics")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Incident Explorer",
        "Trajectory Analysis",
        "Safety Metrics",
        "Incident Memory",
        "Reports",
        "About"
    ]
)

st.sidebar.markdown("---")
st.sidebar.caption("Pedestrian–two-wheeler interaction analysis")


# --------------------------------------------------
# 6. DASHBOARD
# --------------------------------------------------

if page == "Dashboard":

    st.title("ROADMEMORY Dashboard")

    st.write(
        "An incident-memory system for analysing candidate "
        "interactions between pedestrians and two-wheelers."
    )

    show_missing_files()

    total_episodes = len(ranked_df)
    total_observations = len(candidates_df)

    total_sequences = (
        ranked_df["sequence_id"].nunique()
        if "sequence_id" in ranked_df.columns
        else 0
    )

    stored_incidents = len(memory_df)

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Candidate episodes", total_episodes)
    col2.metric("Interaction observations", total_observations)
    col3.metric("Sequences analysed", total_sequences)
    col4.metric("Stored incidents", stored_incidents)

    st.markdown("---")

    if not ranked_df.empty:

        left, right = st.columns(2)

        category_col = find_column(
            ranked_df,
            ["priority_category", "category", "priority"]
        )

        with left:

            st.subheader("Review priority distribution")

            if category_col:

                category_counts = (
                    ranked_df[category_col]
                    .fillna("Unclassified")
                    .value_counts()
                    .reset_index()
                )

                category_counts.columns = [
                    "Priority category",
                    "Episodes"
                ]

                fig = px.pie(
                    category_counts,
                    names="Priority category",
                    values="Episodes",
                    hole=0.45
                )

                st.plotly_chart(fig, width="stretch")

            else:
                st.info("No priority category column was found.")

        with right:

            st.subheader("Episodes by sequence")

            if "sequence_id" in ranked_df.columns:

                sequence_counts = (
                    ranked_df["sequence_id"]
                    .value_counts()
                    .head(10)
                    .reset_index()
                )

                sequence_counts.columns = [
                    "Sequence",
                    "Episodes"
                ]

                fig = px.bar(
                    sequence_counts,
                    x="Sequence",
                    y="Episodes"
                )

                fig.update_layout(xaxis_tickangle=-45)

                st.plotly_chart(fig, width="stretch")

        st.markdown("---")
        st.subheader("Highest-priority episodes for review")

        score_col = find_column(
            ranked_df,
            ["priority_score", "score"]
        )

        if score_col:

            top_episodes = ranked_df.sort_values(
                score_col,
                ascending=False
            ).head(10)

            st.dataframe(
                top_episodes,
                width="stretch",
                hide_index=True
            )

        else:

            st.dataframe(
                ranked_df.head(10),
                width="stretch",
                hide_index=True
            )

    else:

        st.info(
            "No ranked episodes are available yet. "
            "Run rank_interactions.py to generate them."
        )


# --------------------------------------------------
# 7. INCIDENT EXPLORER
# --------------------------------------------------

elif page == "Incident Explorer":

    st.title("Incident Explorer")

    st.write(
        "Explore candidate pedestrian–two-wheeler "
        "interaction episodes detected by ROADMEMORY."
    )

    if ranked_df.empty:

        st.warning("ranked_interactions.csv is not available.")

    else:

        filtered_df = ranked_df.copy()

        if "sequence_id" in filtered_df.columns:

            sequences = sorted(
                filtered_df["sequence_id"]
                .dropna()
                .astype(str)
                .unique()
            )

            selected_sequence = st.selectbox(
                "Select dataset sequence",
                ["All sequences"] + sequences
            )

            if selected_sequence != "All sequences":

                filtered_df = filtered_df[
                    filtered_df["sequence_id"].astype(str)
                    == selected_sequence
                ]

        category_col = find_column(
            filtered_df,
            ["priority_category", "category", "priority"]
        )

        if category_col:

            categories = sorted(
                filtered_df[category_col]
                .dropna()
                .astype(str)
                .unique()
            )

            selected_categories = st.multiselect(
                "Filter by review priority",
                categories,
                default=categories
            )

            filtered_df = filtered_df[
                filtered_df[category_col]
                .astype(str)
                .isin(selected_categories)
            ]

        st.metric("Episodes displayed", len(filtered_df))

        st.dataframe(
            filtered_df,
            width="stretch",
            hide_index=True
        )

        st.download_button(
            "Download filtered episodes",
            data=filtered_df.to_csv(index=False),
            file_name="roadmemory_filtered_episodes.csv",
            mime="text/csv"
        )


# --------------------------------------------------
# 8. TRAJECTORY ANALYSIS
# --------------------------------------------------

elif page == "Trajectory Analysis":

    st.title("Trajectory Analysis")

    st.write(
        "Compare pedestrian and two-wheeler movement "
        "during a candidate interaction."
    )

    if candidates_df.empty:

        st.warning("candidate_interactions.csv is not available.")

    else:

        required_columns = [
            "sequence_id",
            "object_1_id",
            "object_2_id",
            "distance",
            "object_1_x",
            "object_1_y",
            "object_2_x",
            "object_2_y"
        ]

        missing_columns = [
            column for column in required_columns
            if column not in candidates_df.columns
        ]

        if missing_columns:

            st.error(
                "Missing columns: " + ", ".join(missing_columns)
            )

        else:

            sequence_options = sorted(
                candidates_df["sequence_id"]
                .dropna()
                .astype(str)
                .unique()
            )

            selected_sequence = st.selectbox(
                "Dataset sequence",
                sequence_options
            )

            sequence_data = candidates_df[
                candidates_df["sequence_id"].astype(str)
                == selected_sequence
            ].copy()

            person_options = sorted(
                sequence_data["object_1_id"]
                .dropna()
                .astype(str)
                .unique()
            )

            selected_person = st.selectbox(
                "Pedestrian ID",
                person_options
            )

            person_data = sequence_data[
                sequence_data["object_1_id"].astype(str)
                == selected_person
            ]

            two_wheeler_options = sorted(
                person_data["object_2_id"]
                .dropna()
                .astype(str)
                .unique()
            )

            selected_two_wheeler = st.selectbox(
                "Two-wheeler ID",
                two_wheeler_options
            )

            track = person_data[
                person_data["object_2_id"].astype(str)
                == selected_two_wheeler
            ].copy()

            numeric_columns = [
                "object_1_x",
                "object_1_y",
                "object_2_x",
                "object_2_y",
                "distance"
            ]

            for column in numeric_columns:

                track[column] = pd.to_numeric(
                    track[column],
                    errors="coerce"
                )

            timestamp_col = find_column(
                track,
                ["timestamp", "ts"]
            )

            if timestamp_col:

                track["timestamp_numeric"] = pd.to_numeric(
                    track[timestamp_col],
                    errors="coerce"
                )

                track = track.dropna(
                    subset=[
                        "timestamp_numeric",
                        "object_1_x",
                        "object_1_y",
                        "object_2_x",
                        "object_2_y",
                        "distance"
                    ]
                ).sort_values("timestamp_numeric")

                track = track.drop_duplicates(
                    subset=["timestamp_numeric"]
                ).reset_index(drop=True)

                if not track.empty:

                    first_timestamp = (
                        track["timestamp_numeric"].iloc[0]
                    )

                    track["elapsed_seconds"] = (
                        track["timestamp_numeric"]
                        - first_timestamp
                    ) / 1_000_000

                    st.subheader("Distance over time")

                    fig = px.line(
                        track,
                        x="elapsed_seconds",
                        y="distance",
                        title="Pedestrian–two-wheeler distance over time",
                        labels={
                            "elapsed_seconds": "Elapsed time (seconds)",
                            "distance": "Distance (m)"
                        }
                    )

                    st.plotly_chart(fig, width="stretch")

                    min_index = track["distance"].idxmin()
                    closest = track.loc[min_index]

                    col1, col2, col3 = st.columns(3)

                    col1.metric(
                        "Minimum distance",
                        f"{closest['distance']:.3f} m"
                    )

                    col2.metric(
                        "Episode duration",
                        f"{track['elapsed_seconds'].max():.2f} s"
                    )

                    col3.metric(
                        "Observations",
                        len(track)
                    )

                    st.markdown("---")
                    st.subheader("Combined X-Y trajectories")

                    pedestrian_path = pd.DataFrame({
                        "X": track["object_1_x"],
                        "Y": track["object_1_y"],
                        "Road user": "Pedestrian",
                        "Elapsed time": track["elapsed_seconds"]
                    })

                    two_wheeler_path = pd.DataFrame({
                        "X": track["object_2_x"],
                        "Y": track["object_2_y"],
                        "Road user": "Two-wheeler",
                        "Elapsed time": track["elapsed_seconds"]
                    })

                    combined_path = pd.concat(
                        [
                            pedestrian_path,
                            two_wheeler_path
                        ],
                        ignore_index=True
                    )

                    fig = px.line(
                        combined_path,
                        x="X",
                        y="Y",
                        color="Road user",
                        hover_data=["Elapsed time"],
                        title="Pedestrian and two-wheeler movement",
                        labels={
                            "X": "X coordinate (m)",
                            "Y": "Y coordinate (m)"
                        }
                    )

                    fig.add_scatter(
                        x=[closest["object_1_x"]],
                        y=[closest["object_1_y"]],
                        mode="markers",
                        name="Pedestrian – closest point",
                        marker=dict(
                            size=12,
                            symbol="circle-open"
                        )
                    )

                    fig.add_scatter(
                        x=[closest["object_2_x"]],
                        y=[closest["object_2_y"]],
                        mode="markers",
                        name="Two-wheeler – closest point",
                        marker=dict(
                            size=12,
                            symbol="x"
                        )
                    )

                    fig.update_layout(
                        xaxis=dict(
                            scaleanchor="y",
                            scaleratio=1
                        ),
                        yaxis=dict(constrain="domain")
                    )

                    st.plotly_chart(fig, width="stretch")

                    st.caption(
                        "Highlighted markers indicate recorded positions "
                        "at minimum separation. Overlapping paths do not "
                        "necessarily indicate a collision."
                    )

                    st.markdown("---")

                    st.subheader(
                        "Separation between pedestrian and two-wheeler"
                    )

                    fig = px.line(
                        track,
                        x="elapsed_seconds",
                        y="distance",
                        title="How close were the two road users?",
                        labels={
                            "elapsed_seconds": "Elapsed time (seconds)",
                            "distance": "Separation (m)"
                        }
                    )

                    fig.add_hline(
                        y=0.5,
                        line_dash="dash",
                        annotation_text="0.5 m visual reference"
                    )

                    st.plotly_chart(fig, width="stretch")

                    st.caption(
                        "The 0.5 m line is a visual reference, "
                        "not a validated danger threshold."
                    )

                    st.markdown("---")
                    st.subheader("Closest recorded interaction")

                    st.write(
                        f"**Timestamp:** {closest[timestamp_col]}"
                    )

                    st.write(
                        f"**Pedestrian position:** "
                        f"({closest['object_1_x']:.3f}, "
                        f"{closest['object_1_y']:.3f}) m"
                    )

                    st.write(
                        f"**Two-wheeler position:** "
                        f"({closest['object_2_x']:.3f}, "
                        f"{closest['object_2_y']:.3f}) m"
                    )

                    st.subheader("Selected interaction observations")

                    st.dataframe(
                        track,
                        width="stretch",
                        hide_index=True
                    )

                else:

                    st.warning(
                        "No valid trajectory observations were found."
                    )

            else:

                st.warning("No timestamp column was found.")


# --------------------------------------------------
# 9. SAFETY METRICS
# --------------------------------------------------

elif page == "Safety Metrics":

    st.title("Safety Metrics Analysis")

    st.write(
        "Explore estimated Time to Closest Approach (TCA) "
        "and projected pedestrian–two-wheeler separation."
    )

    if safety_df.empty:

        st.warning(
            "safety_metrics.csv is unavailable. "
            "Run calculate_safety_metrics.py first."
        )

    else:

        required = [
            "sequence_id",
            "pedestrian_id",
            "two_wheeler_id",
            "minimum_observed_distance_xy_metres",
            "tca_seconds",
            "predicted_minimum_separation_xy_metres"
        ]

        missing = [
            col for col in required
            if col not in safety_df.columns
        ]

        if missing:

            st.error(
                "Missing columns: " + ", ".join(missing)
            )

        else:

            data = safety_df.copy()

            numeric_columns = [
                "minimum_observed_distance_xy_metres",
                "tca_seconds",
                "predicted_minimum_separation_xy_metres"
            ]

            for col in numeric_columns:

                data[col] = pd.to_numeric(
                    data[col],
                    errors="coerce"
                )

            sequences = sorted(
                data["sequence_id"]
                .dropna()
                .astype(str)
                .unique()
            )

            selected_sequence = st.selectbox(
                "Select dataset sequence",
                ["All sequences"] + sequences
            )

            if selected_sequence != "All sequences":

                data = data[
                    data["sequence_id"].astype(str)
                    == selected_sequence
                ].copy()

            valid_tca = data["tca_seconds"].dropna()

            valid_predictions = data.dropna(
                subset=[
                    "predicted_minimum_separation_xy_metres"
                ]
            )

            st.markdown("---")

            col1, col2, col3, col4 = st.columns(4)

            col1.metric(
                "Episodes analysed",
                len(data)
            )

            col2.metric(
                "Valid TCA estimates",
                len(valid_tca)
            )

            col3.metric(
                "Episodes without TCA",
                data["tca_seconds"].isna().sum()
            )

            col4.metric(
                "Mean observed separation",
                (
                    f"{data['minimum_observed_distance_xy_metres'].mean():.3f} m"
                    if not data.empty else "N/A"
                )
            )

            st.markdown("---")
            st.subheader("TCA distribution")

            if not valid_tca.empty:

                fig = px.histogram(
                    data.dropna(subset=["tca_seconds"]),
                    x="tca_seconds",
                    nbins=25,
                    title="Distribution of estimated TCA",
                    labels={
                        "tca_seconds": "TCA (seconds)",
                        "count": "Episodes"
                    }
                )

                st.plotly_chart(
                    fig,
                    width="stretch"
                )

            else:

                st.info(
                    "No valid TCA estimates for this selection."
                )

            st.markdown("---")

            st.subheader("Observed vs predicted separation")

            if not valid_predictions.empty:

                fig = px.scatter(
                    valid_predictions,
                    x="minimum_observed_distance_xy_metres",
                    y="predicted_minimum_separation_xy_metres",
                    hover_data=[
                        "sequence_id",
                        "pedestrian_id",
                        "two_wheeler_id",
                        "tca_seconds"
                    ],
                    title="Recorded and projected separation",
                    labels={
                        "minimum_observed_distance_xy_metres":
                            "Minimum observed separation (m)",
                        "predicted_minimum_separation_xy_metres":
                            "Projected separation (m)"
                    }
                )

                st.plotly_chart(
                    fig,
                    width="stretch"
                )

            else:

                st.info(
                    "No predicted separation values available."
                )

            st.markdown("---")
            st.subheader("Interaction safety metrics")

            display_columns = [
                "sequence_id",
                "pedestrian_id",
                "two_wheeler_id",
                "minimum_observed_distance_xy_metres",
                "tca_seconds",
                "predicted_minimum_separation_xy_metres"
            ]

            display_data = data[display_columns].copy()

            display_data = display_data.sort_values(
                "predicted_minimum_separation_xy_metres",
                na_position="last"
            )

            st.dataframe(
                display_data,
                width="stretch",
                hide_index=True
            )

            st.download_button(
                "Download safety metrics",
                data=data.to_csv(index=False),
                file_name="roadmemory_safety_metrics.csv",
                mime="text/csv"
            )

            st.caption(
                "TCA and projected separation are experimental "
                "constant-relative-velocity estimates based on "
                "smoothed horizontal trajectories. They are not "
                "validated collision predictions or accident "
                "probabilities. Small projected separations require "
                "trajectory and video validation."
            )


# --------------------------------------------------
# 10. INCIDENT MEMORY
# --------------------------------------------------

elif page == "Incident Memory":

    st.title("Incident Memory")

    st.write(
        "Previously detected interaction episodes stored "
        "in the ROADMEMORY SQLite database."
    )

    if memory_df.empty:

        st.warning(
            "No saved incidents were found. "
            "Run incident_memory.py to populate the database."
        )

    else:

        col1, col2 = st.columns(2)

        col1.metric("Stored episodes", len(memory_df))

        if "sequence_id" in memory_df.columns:

            col2.metric(
                "Sequences in memory",
                memory_df["sequence_id"].nunique()
            )

        st.subheader("Stored incident records")

        st.dataframe(
            memory_df,
            width="stretch",
            hide_index=True
        )

        st.markdown("---")
        st.subheader("Sequences with the most stored episodes")

        if "sequence_id" in memory_df.columns:

            counts = (
                memory_df["sequence_id"]
                .value_counts()
                .head(10)
                .reset_index()
            )

            counts.columns = [
                "Sequence",
                "Stored episodes"
            ]

            fig = px.bar(
                counts,
                x="Sequence",
                y="Stored episodes",
                title="Stored episodes by dataset sequence"
            )

            fig.update_layout(xaxis_tickangle=-45)

            st.plotly_chart(
                fig,
                width="stretch"
            )

            st.caption(
                "Sequence IDs identify dataset recordings. "
                "They do not represent geographic locations or "
                "confirmed road hotspots."
            )

        st.download_button(
            "Download incident memory",
            data=memory_df.to_csv(index=False),
            file_name="roadmemory_incident_memory.csv",
            mime="text/csv"
        )


# --------------------------------------------------
# 11. REPORTS
# --------------------------------------------------

elif page == "Reports":

    st.title("Reports and Downloads")

    st.write(
        "Download the results generated by the ROADMEMORY "
        "interaction-analysis pipeline."
    )

    if not ranked_df.empty:

        st.subheader("Ranked interaction episodes")

        st.download_button(
            "Download ranked interactions",
            data=ranked_df.to_csv(index=False),
            file_name="ranked_interactions.csv",
            mime="text/csv"
        )

    if not episodes_df.empty:

        st.subheader("Interaction episode data")

        st.download_button(
            "Download interaction episodes",
            data=episodes_df.to_csv(index=False),
            file_name="interaction_episodes.csv",
            mime="text/csv"
        )

    if not candidates_df.empty:

        st.subheader("Candidate interaction observations")

        st.download_button(
            "Download candidate observations",
            data=candidates_df.to_csv(index=False),
            file_name="candidate_interactions.csv",
            mime="text/csv"
        )

    if not safety_df.empty:

        st.subheader("Safety metrics")

        st.download_button(
            "Download safety metrics",
            data=safety_df.to_csv(index=False),
            file_name="safety_metrics.csv",
            mime="text/csv"
        )

    if (
        ranked_df.empty
        and episodes_df.empty
        and candidates_df.empty
        and safety_df.empty
    ):

        st.warning("No report files are available yet.")


# --------------------------------------------------
# 12. ABOUT
# --------------------------------------------------

elif page == "About":

    st.title("About ROADMEMORY")

    st.write("""
    **ROADMEMORY – An Adaptive Near-Miss Analytics and Incident-Memory System**

    ROADMEMORY is a prototype designed to analyse interactions
    between pedestrians and two-wheelers using recorded trajectory data.

    The current system:

    1. Reads pedestrian and two-wheeler trajectory observations.
    2. Identifies candidate interactions using recorded distances.
    3. Groups observations into interaction episodes.
    4. Calculates episode-level measurements.
    5. Assigns preliminary review-priority scores.
    6. Stores episode records in an SQLite incident memory.
    7. Estimates Time to Closest Approach (TCA) using smoothed
       horizontal relative trajectories.
    8. Provides a dashboard to explore and download results.

    **Dataset measurement units**

    - Coordinates and distances: metres (m).
    - Object velocities: kilometres per hour (km/h).
    - Closing rate: metres per second (m/s).
    - TCA: seconds (s).

    **Important limitations**

    - A close interaction is not automatically a confirmed near-miss.
    - Priority scores are preliminary heuristic scores, not accident probabilities.
    - TCA estimates are experimental and require validation.
    - Predicted separation assumes constant relative velocity.
    - PET is not yet reliably calculated and is excluded from risk ranking.
    - Dataset sequence IDs are not real-world geographic locations.
    - The current system does not yet have a validated self-learning model.
    """)

    st.markdown("---")
    st.caption("ROADMEMORY | Prototype dashboard")
