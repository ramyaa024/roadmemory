
import csv
from pathlib import Path

INPUT_FILE = "interaction_episodes.csv"
OUTPUT_FILE = "ranked_interactions.csv"


def number(row, field):
    value = row.get(field, "")
    return float(value) if value not in ("", None) else None


def main():
    with open(INPUT_FILE, "r", newline="", encoding="utf-8") as file:
        episodes = list(csv.DictReader(file))

    if not episodes:
        print("No episodes found.")
        return

    distances = [
        number(row, "minimum_distance")
        for row in episodes
    ]

    durations = [
        number(row, "duration_seconds")
        for row in episodes
    ]

    closing_rates = [
        number(row, "average_closing_rate_coordinate_units_per_second")
        for row in episodes
    ]

    valid_closing = [x for x in closing_rates if x is not None]

    min_distance_limit = max(distances)
    max_duration = max(durations)
    max_closing = max(valid_closing, default=0)

    for row in episodes:
        distance = number(row, "minimum_distance")
        duration = number(row, "duration_seconds")
        closing = number(
            row,
            "average_closing_rate_coordinate_units_per_second"
        )

        # Normalized indicators, not calibrated probabilities.
        proximity_score = (
            1 - distance / min_distance_limit
            if min_distance_limit > 0 else 0
        )

        duration_score = (
            duration / max_duration if max_duration > 0 else 0
        )

        closing_score = (
            max(0, closing) / max_closing
            if closing is not None and max_closing > 0 else 0
        )

        score = (
            0.50 * proximity_score
            + 0.20 * duration_score
            + 0.30 * closing_score
        )

        row["priority_score"] = round(score * 100, 2)

        if score >= 0.70:
            row["priority_category"] = "High priority for review"
        elif score >= 0.40:
            row["priority_category"] = "Medium priority for review"
        else:
            row["priority_category"] = "Lower priority for review"

    episodes.sort(
        key=lambda row: float(row["priority_score"]),
        reverse=True
    )

    fieldnames = list(episodes[0].keys())

    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(episodes)

    print(f"Total episodes ranked: {len(episodes)}")
    print(f"Saved to: {Path(OUTPUT_FILE).resolve()}")

    print("\nTop 10 episodes for review:")

    for row in episodes[:10]:
        print(
            row["sequence_id"],
            row["pedestrian_id"],
            row["two_wheeler_id"],
            row["priority_score"],
            row["priority_category"]
        )


if __name__ == "__main__":
    main()
