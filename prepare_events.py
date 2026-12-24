
import pandas as pd

input_file = r"D:\road safety\imptc_samples\0000_20230322_081506\potential_conflicts.csv"
output_file = r"D:\road safety\imptc_samples\0000_20230322_081506\conflict_events.csv"

df = pd.read_csv(input_file)

# Group observations belonging to the same vehicle-VRU pair
events = df.groupby(["vehicle_id", "vru_id"]).agg(
    observation_count=("timestamp", "count"),
    min_distance=("distance_m", "min"),
    avg_distance=("distance_m", "mean"),
    avg_vehicle_speed=("vehicle_speed", "mean"),
    avg_vru_speed=("vru_speed", "mean")
).reset_index()

events.to_csv(output_file, index=False)

print("Total interaction pairs:", len(events))
print("Saved events to:", output_file)
print(events.head(10))
