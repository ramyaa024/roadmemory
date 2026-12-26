
import csv
from pathlib import Path
from collections import defaultdict

INPUT_FILE = "candidate_interactions.csv"
OUTPUT_FILE = "interaction_episodes.csv"

# A gap greater than 0.1 seconds starts a new episode.
MAX_GAP_MICROSECONDS = 100000


def load_interactions():
    groups = defaultdict(list)

    with open(INPUT_FILE, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row in reader:
            key = (
                row["sequence_id"],
                row["object_1_id"],
                row["object_2_id"]
            )

            row["timestamp"] = int(row["timestamp"])
            row["distance"] = float(row["distance"])

            for field in [
                "object_1_x", "object_1_y", "object_1_z",
                "object_2_x", "object_2_y", "object_2_z",
                "object_1_velocity", "object_2_velocity",
                "speed_difference"
            ]:
                value = row.get(field, "")
                row[field] = float(value) if value not in ("", None) else None

            groups[key].append(row)

    return groups


def split_into_episodes(observations):
    observations.sort(key=lambda row: row["timestamp"])

    episodes = []
    current_episode = []

    for observation in observations:
        if current_episode:
            gap = (
                observation["timestamp"]
                - current_episode[-1]["timestamp"]
            )

            if gap > MAX_GAP_MICROSECONDS:
                episodes.append(current_episode)
                current_episode = []

        current_episode.append(observation)

    if current_episode:
        episodes.append(current_episode)

    return episodes


def average(values):
    valid = [value for value in values if value is not None]
    return sum(valid) / len(valid) if valid else None


def build_episode_record(sequence_id, episode_number, observations):
    first = observations[0]
    last = observations[-1]

    distances = [row["distance"] for row in observations]
    closest = min(observations, key=lambda row: row["distance"])

    duration = (
        last["timestamp"] - first["timestamp"]
    ) / 1_000_000

    # Positive means the distance decreased on average.
    # Units are coordinate-units per second until dataset units are verified.
    if duration > 0:
        average_closing_rate = (
            distances[0] - distances[-1]
        ) / duration
    else:
        average_closing_rate = None

    return {
        "sequence_id": sequence_id,
        "episode_id": episode_number,
        "pedestrian_id": first["object_1_id"],
        "two_wheeler_id": first["object_2_id"],
        "two_wheeler_type": first["object_2_class"],

        "start_timestamp": first["timestamp"],
        "end_timestamp": last["timestamp"],

        "observation_count": len(observations),
        "duration_seconds": round(duration, 4),

        "minimum_distance": round(min(distances), 4),
        "average_distance": round(sum(distances) / len(distances), 4),
        "starting_distance": round(distances[0], 4),
        "ending_distance": round(distances[-1], 4),

        "closest_timestamp": closest["timestamp"],

        "average_pedestrian_speed": average(
            [row["object_1_velocity"] for row in observations]
        ),
        "average_two_wheeler_speed": average(
            [row["object_2_velocity"] for row in observations]
        ),
        "average_speed_difference": average(
            [row["speed_difference"] for row in observations]
        ),

        "average_closing_rate_coordinate_units_per_second": (
            round(average_closing_rate, 4)
            if average_closing_rate is not None
            else ""
        )
    }


def main():
    print("ROADMEMORY — EPISODE ANALYSIS")

    groups = load_interactions()

    print(f"Unique road-user pairs: {len(groups)}")

    all_episodes = []

    for (sequence_id, pedestrian_id, two_wheeler_id), observations in groups.items():

        episodes = split_into_episodes(observations)

        for number, episode in enumerate(episodes, start=1):
            record = build_episode_record(
                sequence_id,
                number,
                episode
            )

            all_episodes.append(record)

    if not all_episodes:
        print("No episodes were created.")
        return

    fieldnames = list(all_episodes[0].keys())

    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(all_episodes)

    print(f"\nInteraction episodes created: {len(all_episodes)}")
    print(f"Saved to: {Path(OUTPUT_FILE).resolve()}")

    print("\nFirst five episodes:")

    for episode in all_episodes[:5]:
        print(episode)


if __name__ == "__main__":
    main()
