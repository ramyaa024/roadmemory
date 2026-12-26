
import pandas as pd
import numpy as np
from pathlib import Path

# --------------------------------------------------
# ROADMEMORY - SMOOTHED TCA ANALYSIS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = BASE_DIR / "candidate_interactions.csv"
OUTPUT_FILE = BASE_DIR / "safety_metrics.csv"

MAX_TIME_GAP = 0.1       # Split episodes at gaps over 0.1 seconds
SMOOTHING_WINDOW = 5     # Five observations at 25 Hz
MAX_TCA_HORIZON = 3.0    # Only consider projections within 3 seconds


def calculate_metrics():

    if not INPUT_FILE.exists():
        print("ERROR: candidate_interactions.csv not found.")
        return

    df = pd.read_csv(INPUT_FILE)

    required_columns = [
        "sequence_id",
        "timestamp",
        "object_1_id",
        "object_2_id",
        "object_1_x",
        "object_1_y",
        "object_2_x",
        "object_2_y"
    ]

    missing = [col for col in required_columns if col not in df.columns]

    if missing:
        print("Missing columns:", missing)
        return

    # Convert timestamps and coordinates
    numeric_columns = [
        "timestamp",
        "object_1_x",
        "object_1_y",
        "object_2_x",
        "object_2_y"
    ]

    for col in numeric_columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=required_columns).copy()

    # Remove duplicate observations for the same pair and timestamp
    group_columns = [
        "sequence_id",
        "object_1_id",
        "object_2_id",
        "timestamp"
    ]

    df = (
        df.groupby(group_columns, as_index=False)[
            ["object_1_x", "object_1_y",
             "object_2_x", "object_2_y"]
        ]
        .mean()
    )

    results = []

    pair_columns = [
        "sequence_id",
        "object_1_id",
        "object_2_id"
    ]

    for pair_key, group in df.groupby(pair_columns):

        group = group.sort_values("timestamp").copy()

        # Convert timestamps to seconds relative to this pair
        group["time_seconds"] = (
            group["timestamp"] - group["timestamp"].min()
        ) / 1_000_000

        # Relative horizontal position (two-wheeler - pedestrian)
        group["rx"] = group["object_2_x"] - group["object_1_x"]
        group["ry"] = group["object_2_y"] - group["object_1_y"]

        # Actual horizontal separation
        group["distance_xy"] = np.sqrt(
            group["rx"]**2 + group["ry"]**2
        )

        # Split into separate episodes when there is a large time gap
        group["dt"] = group["time_seconds"].diff()

        group["episode_number"] = (
            (group["dt"] > MAX_TIME_GAP)
            .fillna(True)
            .cumsum()
        )

        for episode_number, episode in group.groupby("episode_number"):

            episode = episode.sort_values("timestamp").copy()

            if len(episode) < 5:
                continue

            time = episode["time_seconds"].to_numpy()

            # Ensure timestamps are strictly increasing
            if np.any(np.diff(time) <= 0):
                continue

            # Smooth relative positions using a centred rolling mean.
            # This is retrospective analysis, not real-time prediction.
            smooth_rx = (
                episode["rx"]
                .rolling(
                    window=SMOOTHING_WINDOW,
                    center=True,
                    min_periods=3
                )
                .mean()
                .interpolate(limit_direction="both")
                .to_numpy()
            )

            smooth_ry = (
                episode["ry"]
                .rolling(
                    window=SMOOTHING_WINDOW,
                    center=True,
                    min_periods=3
                )
                .mean()
                .interpolate(limit_direction="both")
                .to_numpy()
            )

            # Estimate smoothed relative velocity in metres/second
            vx = np.gradient(smooth_rx, time)
            vy = np.gradient(smooth_ry, time)

            speed_squared = vx**2 + vy**2

            # Dot product: negative means horizontal separation is decreasing
            dot_product = smooth_rx * vx + smooth_ry * vy

            valid = (
                (speed_squared > 1e-6) &
                (dot_product < 0)
            )

            tca = np.full(len(episode), np.nan)
            predicted_separation = np.full(len(episode), np.nan)

            # Time to closest approach
            tca[valid] = (
                -dot_product[valid] / speed_squared[valid]
            )

            # Retain only future projections within the chosen horizon
            valid = (
                valid &
                (tca > 0) &
                (tca <= MAX_TCA_HORIZON)
            )

            # Predicted horizontal separation at closest approach
            predicted_separation[valid] = np.sqrt(
                np.maximum(
                    0,
                    (
                        smooth_rx[valid] + vx[valid] * tca[valid]
                    )**2 +
                    (
                        smooth_ry[valid] + vy[valid] * tca[valid]
                    )**2
                )
            )

            valid_indices = np.where(valid)[0]

            if len(valid_indices) > 0:

                # Select the smallest predicted separation,
                # not simply the smallest TCA.
                best_index = valid_indices[
                    np.argmin(predicted_separation[valid_indices])
                ]

                selected_tca = tca[best_index]
                selected_prediction = predicted_separation[best_index]

                selected_time = time[best_index]

            else:
                selected_tca = np.nan
                selected_prediction = np.nan
                selected_time = np.nan

            results.append({
                "sequence_id": pair_key[0],
                "pedestrian_id": pair_key[1],
                "two_wheeler_id": pair_key[2],
                "episode_number": int(episode_number),
                "observation_count": len(episode),
                "duration_seconds": time[-1] - time[0],

                # Actual observed horizontal separation
                "minimum_observed_distance_xy_metres":
                    episode["distance_xy"].min(),

                # Smoothed TCA estimate at the selected observation
                "tca_seconds": selected_tca,

                # Predicted horizontal separation at that TCA
                "predicted_minimum_separation_xy_metres":
                    selected_prediction,

                "tca_observation_time_seconds": selected_time,
                "valid_tca_observations": int(valid.sum())
            })

    if not results:
        print("No valid episodes found.")
        return

    output = pd.DataFrame(results)

    output.to_csv(OUTPUT_FILE, index=False)

    print("\nROADMEMORY - SMOOTHED TCA ANALYSIS")
    print("----------------------------------------")
    print("Episodes analysed:", len(output))
    print("Episodes with TCA estimates:",
          output["tca_seconds"].notna().sum())
    print("Episodes without TCA estimates:",
          output["tca_seconds"].isna().sum())
    print("Saved to:", OUTPUT_FILE)

    print("\nFirst 10 results:")
    print(output.head(10).to_string(index=False))


if __name__ == "__main__":
    calculate_metrics()
