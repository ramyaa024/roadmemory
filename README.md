

# ROADMEMORY
### A Self-Learning Near-Miss Detection Network

**Theme:** Protecting Two-Wheeler Riders and Pedestrians

## 1. About the Project

ROADMEMORY is a software-based road-safety analytics system designed to identify and analyse potentially dangerous interactions between pedestrians and two-wheeler riders.

Pedestrians and two-wheelers often share road space, creating situations where their paths come very close to one another. ROADMEMORY uses trajectory data to identify these candidate interactions, analyse their movement patterns and store the results for future reference.

The main idea behind the project is to maintain an incident memory that allows previously identified interactions to be reviewed and compared. This can help in understanding recurring patterns that may deserve further road-safety investigation.

## 2. Problem Definition

Interactions between pedestrians and two-wheeler riders can create potential safety concerns, particularly in busy urban areas and shared road spaces.

However, these interactions are not always recorded or examined systematically. Without a way to analyse and retain information about them, recurring patterns may go unnoticed.

ROADMEMORY aims to address this problem through trajectory-based interaction analysis and an incident-recording system.

## 3. Road Users and Locations

The current prototype focuses on:

- Pedestrians
- Motorcycles
- Scooters

The system is intended to support the analysis of interactions in urban roads, busy junctions and other areas where pedestrians and two-wheelers frequently share road space.

## 4. Proposed Solution

ROADMEMORY processes trajectory data to identify candidate interactions between pedestrians and two-wheelers.

The system follows these main stages:

1. **Trajectory Processing:** Reads road-user position, timestamp and velocity information from the dataset.
2. **Interaction Detection:** Identifies pedestrian–two-wheeler pairs that come within the selected distance threshold.
3. **Episode Generation:** Groups continuous observations of the same road-user pair into interaction episodes.
4. **Interaction Ranking:** Assigns preliminary priority scores using distance, duration and closing-rate measurements.
5. **Safety Analysis:** Calculates experimental Time of Closest Approach (TCA) estimates using relative movement.
6. **Incident Memory:** Stores the interaction records in an SQLite database.
7. **Visualisation:** Displays the results through an interactive Streamlit dashboard.

## 5. Novelty

The main feature of ROADMEMORY is its incident memory.

Instead of treating every interaction as an isolated event, the system stores previously identified interactions so they can be reviewed and compared.

This provides a foundation for studying recurring interaction patterns and identifying locations or situations that may require further investigation.

The current prototype implements incident storage and analysis. More advanced automatic pattern learning is a possible future improvement.

## 6. Dataset and Evidence

The project uses the IMPTC road-user trajectory dataset.

The dataset contains 270 sequences with trajectory information for different road users, including pedestrians, motorcycles and scooters.

The current prototype has processed:

- Approximately 1.7 million trajectory observations.
- 11,826 candidate interaction observations.
- 129 candidate interaction episodes.
- 124 episodes included in the latest TCA analysis.
- 116 episodes with valid TCA estimates in that analysis.

These results demonstrate the prototype's ability to process trajectory data, identify candidate interactions and perform further analysis.

**Important:** Candidate interactions are not automatically confirmed near-miss incidents. The results require further validation against the original road-scene data.

## 7. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Pandas | Data processing and analysis |
| NumPy | Numerical calculations |
| Streamlit | Interactive dashboard |
| Plotly | Interactive graphs and visualisations |
| SQLite | Incident storage and management |
| OpenCV | Video and frame processing during validation |

## 8. Project Structure

The main project files are organised as follows:

```text
roadmemory/
│
├── app.py
│
├── detect_interactions.py
├── build_episodes.py
├── rank_interactions.py
├── calculate_safety_metrics.py
├── incident_memory.py
│
├── candidate_interactions.csv
├── interaction_episodes.csv
├── ranked_interactions.csv
├── safety_metrics.csv
│
├── roadmemory.db
│
├── extracted_frames/
│
└── README.md
```

**Main scripts:**

- `detect_interactions.py` – Identifies candidate pedestrian–two-wheeler interactions.
- `build_episodes.py` – Groups observations into interaction episodes.
- `rank_interactions.py` – Calculates preliminary interaction priority scores.
- `calculate_safety_metrics.py` – Calculates experimental TCA estimates and predicted separation.
- `incident_memory.py` – Stores incident information in the SQLite database.
- `app.py` – Runs the Streamlit dashboard.

## 9. Installation and Execution

### Requirements

- Python
- pip
- The IMPTC trajectory dataset
- Required Python libraries

### Step 1: Install dependencies

Open a terminal in the project directory and run:

```bash
python -m pip install pandas numpy streamlit plotly
```

### Step 2: Place the dataset

Download and extract the dataset separately.

Keep the project and dataset folders in the following arrangement:

```text
Road safety hackathon/
│
├── dataset/
│
└── roadmemory/
    ├── app.py
    ├── detect_interactions.py
    └── ...
```

### Step 3: Run the analysis pipeline

Run the scripts in this order:

```bash
python detect_interactions.py
python build_episodes.py
python rank_interactions.py
python calculate_safety_metrics.py
python incident_memory.py
```

This generates the analysis files and updates the incident database.

### Step 4: Launch the dashboard

```bash
python -m streamlit run app.py
```

The dashboard will normally open at:

`http://localhost:8501`

Keep the terminal open while using the application.

## 10. Dashboard Features

The ROADMEMORY dashboard currently includes:

- **Dashboard:** Overview of the analysed interactions and project statistics.
- **Incident Explorer:** Explore individual candidate interaction episodes.
- **Trajectory Analysis:** Visualise pedestrian and two-wheeler movement paths and distance changes over time.
- **Safety Metrics:** Examine TCA estimates and predicted separation measurements.
- **Incident Memory:** View previously stored interaction records.
- **Reports:** Access and download analysis results.
- **About:** Project information and limitations.

## 11. Current Limitations

The current version is a research-oriented prototype and has certain limitations:

- It relies on existing trajectory data rather than detecting road users directly from live video.
- Proximity-based detection does not automatically confirm a near miss.
- Priority scores are preliminary heuristic scores, not calibrated accident-risk probabilities.
- TCA estimates are based on simplified movement assumptions and require further validation.
- The current system has not yet been tested as a live road-monitoring or alert system.
- Its incident memory stores records, but does not yet implement advanced automatic machine-learning-based pattern discovery.

## 12. Future Scope

Future improvements could include:

- Validation using original road-scene videos.
- More accurate trajectory-based safety measurements.
- Improved identification of recurring interaction patterns.
- Integration with real-time camera-based tracking systems.
- Testing across additional road locations and datasets.
- More advanced visual reports and location-based risk analysis.

The long-term goal is to make ROADMEMORY a useful analytical tool for understanding recurring road-safety concerns and supporting better-informed road planning.

## 13. Team

**Project:** ROADMEMORY

**Team Members:**
Harshavardni.G.S
Ramya N

## Demo and Presentation

- **Demo Video:** [Watch ROADMEMORY Demo](https://drive.google.com/file/d/1LAyzWsnv0SM4KWoCjlKwoMzrgmXLXklR/view?usp=sharing)
- **Pitch Deck:** [View ROADMEMORY Pitch Deck](https://docs.google.com/presentation/d/16pH8wISMHQLmh971QDr8gRWEb3HO37GH/edit?usp=sharing&ouid=107834441537837286431&rtpof=true&sd=true)
- **GitHub Repository:** [ROADMEMORY](https://github.com/ramyaa024/roadmemory)



---

**ROADMEMORY – Turning Road-User Trajectories into Road-Safety Insights.**

