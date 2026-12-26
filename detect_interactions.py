
import json
import csv
from pathlib import Path
from collections import defaultdict
from math import sqrt

DATASET_DIR = Path("..") / "dataset"
DISTANCE_THRESHOLD = 5.0
OUTPUT_FILE = "candidate_interactions.csv"

def main():
    observations = defaultdict(list)

    print("ROADMEMORY")
    print("Loading trajectory data...")

    for sequence_folder in DATASET_DIR.iterdir():
        if not sequence_folder.is_dir():
            continue

        sequence_id = sequence_folder.name

        for category in ["vehicles", "vrus"]:
            category_folder = sequence_folder / category

            if not category_folder.exists():
                continue

            for track_folder in category_folder.iterdir():
                track_file = track_folder / "track.json"

                if not track_file.exists():
                    continue

                try:
                    with open(track_file, "r", encoding="utf-8") as f:
                        track = json.load(f)

                    class_name = track.get("overview", {}).get(
                        "class_name", ""
                    ).lower()

                    if class_name not in ["person", "motorcycle", "scooter"]:
                        continue

                    for frame in track.get("track_data", {}).values():
                        timestamp = str(frame.get("ts", ""))
                        coords = frame.get("coordinates")
                        velocity = frame.get("velocity")

                        if not timestamp or not coords or len(coords) < 3:
                            continue

                        try:
                            x, y, z = map(float, coords[:3])
                            velocity = (
                                float(velocity)
                                if velocity is not None else None
                            )
                        except (ValueError, TypeError):
                            continue

                        observations[(sequence_id, timestamp)].append({
                            "id": track_folder.name,
                            "class": class_name,
                            "x": x,
                            "y": y,
                            "z": z,
                            "velocity": velocity
                        })

                except (OSError, json.JSONDecodeError) as error:
                    print(f"Skipping {track_file}: {error}")

    print(f"Trajectory observations loaded: {sum(map(len, observations.values()))}")

    results = []

    print("Detecting candidate interactions...")

    for (sequence_id, timestamp), objects in observations.items():
        people = [o for o in objects if o["class"] == "person"]
        two_wheelers = [
            o for o in objects
            if o["class"] in ["motorcycle", "scooter"]
        ]

        for person in people:
            for vehicle in two_wheelers:
                distance = sqrt(
                    (person["x"] - vehicle["x"]) ** 2
                    + (person["y"] - vehicle["y"]) ** 2
                )

                if distance <= DISTANCE_THRESHOLD:
                    pv = person["velocity"]
                    vv = vehicle["velocity"]

                    results.append({
                        "sequence_id": sequence_id,
                        "timestamp": timestamp,
                        "object_1_id": person["id"],
                        "object_1_class": person["class"],
                        "object_1_x": person["x"],
                        "object_1_y": person["y"],
                        "object_1_z": person["z"],
                        "object_1_velocity": pv if pv is not None else "",
                        "object_2_id": vehicle["id"],
                        "object_2_class": vehicle["class"],
                        "object_2_x": vehicle["x"],
                        "object_2_y": vehicle["y"],
                        "object_2_z": vehicle["z"],
                        "object_2_velocity": vv if vv is not None else "",
                        "distance": round(distance, 4),
                        "speed_difference": (
                            round(abs(pv - vv), 4)
                            if pv is not None and vv is not None
                            else ""
                        )
                    })

    if not results:
        print("No candidate interactions found.")
        return

    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(results[0].keys()))
        writer.writeheader()
        writer.writerows(results)

    print(f"Candidate interaction observations: {len(results)}")
    print(f"Saved to: {Path(OUTPUT_FILE).resolve()}")

    print("\nFirst result:")
    print(results[0])


if __name__ == "__main__":
    main()
