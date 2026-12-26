
import csv
import sqlite3
from pathlib import Path

INPUT_FILE = "ranked_interactions.csv"
DATABASE_FILE = "roadmemory.db"


def create_table(connection):
    connection.execute("""
        CREATE TABLE IF NOT EXISTS roadmemory_incidents (
            sequence_id TEXT NOT NULL,
            pedestrian_id TEXT NOT NULL,
            two_wheeler_id TEXT NOT NULL,
            episode_id INTEGER NOT NULL,

            two_wheeler_type TEXT,
            duration_seconds REAL,
            observation_count INTEGER,
            minimum_distance REAL,
            average_distance REAL,
            priority_score REAL,
            priority_category TEXT,

            start_timestamp INTEGER,
            end_timestamp INTEGER,

            PRIMARY KEY (
                sequence_id,
                pedestrian_id,
                two_wheeler_id,
                episode_id
            )
        )
    """)

    connection.commit()


def store_incidents(connection):
    with open(INPUT_FILE, "r", newline="", encoding="utf-8") as file:
        incidents = csv.DictReader(file)

        count = 0

        for row in incidents:
            connection.execute("""
                INSERT OR REPLACE INTO roadmemory_incidents (
                    sequence_id,
                    pedestrian_id,
                    two_wheeler_id,
                    episode_id,
                    two_wheeler_type,
                    duration_seconds,
                    observation_count,
                    minimum_distance,
                    average_distance,
                    priority_score,
                    priority_category,
                    start_timestamp,
                    end_timestamp
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                row["sequence_id"],
                row["pedestrian_id"],
                row["two_wheeler_id"],
                int(row["episode_id"]),
                row["two_wheeler_type"],
                float(row["duration_seconds"]),
                int(row["observation_count"]),
                float(row["minimum_distance"]),
                float(row["average_distance"]),
                float(row["priority_score"]),
                row["priority_category"],
                int(row["start_timestamp"]),
                int(row["end_timestamp"])
            ))

            count += 1

    connection.commit()
    return count


def show_memory(connection):
    total = connection.execute(
        "SELECT COUNT(*) FROM roadmemory_incidents"
    ).fetchone()[0]

    print(f"\nTotal incidents stored: {total}")

    print("\nEpisodes grouped by sequence:")

    rows = connection.execute("""
        SELECT
            sequence_id,
            COUNT(*) AS episode_count,
            ROUND(MIN(minimum_distance), 4) AS closest_distance,
            ROUND(AVG(priority_score), 2) AS average_priority
        FROM roadmemory_incidents
        GROUP BY sequence_id
        ORDER BY episode_count DESC
    """).fetchall()

    for row in rows:
        print(row)


def main():
    if not Path(INPUT_FILE).exists():
        print("Ranked interactions file not found.")
        return

    connection = sqlite3.connect(DATABASE_FILE)

    try:
        create_table(connection)

        count = store_incidents(connection)

        print(f"Incidents processed: {count}")
        print(f"Database: {Path(DATABASE_FILE).resolve()}")

        show_memory(connection)

    finally:
        connection.close()


if __name__ == "__main__":
    main()
