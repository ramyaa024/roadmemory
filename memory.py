
import sqlite3
import pandas as pd
from pathlib import Path

BASE = Path(r"D:\ROADMEMORY")

CSV_FILE = BASE / "combined_clustered_conflicts.csv"
DB_FILE = BASE / "roadmemory.db"

df = pd.read_csv(CSV_FILE)

connection = sqlite3.connect(DB_FILE)

df.to_sql(
    "conflict_memory",
    connection,
    if_exists="replace",
    index=False
)

print("ROADMEMORY DATABASE CREATED")

print("\nStored fingerprints:",
      pd.read_sql(
          "SELECT COUNT(*) AS total FROM conflict_memory",
          connection
      ).iloc[0]["total"])

print("\nStored by road-user category:")

print(pd.read_sql(
    """
    SELECT vru_class, COUNT(*) AS total
    FROM conflict_memory
    GROUP BY vru_class
    """,
    connection
))

connection.close()

print("\nDatabase saved:", DB_FILE)
