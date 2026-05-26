"""Configuration values for the QueueTwin prototype."""

from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
OUTPUTS_DIR = PROJECT_ROOT / "outputs"
NOTEBOOKS_DIR = PROJECT_ROOT / "notebooks"

SYNTHETIC_DATA_PATH = DATA_DIR / "synthetic_vehicle_inspection_data.csv"
SUMMARY_METRICS_PATH = OUTPUTS_DIR / "summary_metrics.csv"
OPTIMISATION_SUMMARY_PATH = OUTPUTS_DIR / "optimisation_summary.txt"

RANDOM_SEED = 42

START_DATE = "2026-01-05"
N_WORKING_DAYS = 20
WORKDAY_START = "08:00"
WORKDAY_END = "17:00"
LUNCH_START_HOUR = 12
LUNCH_END_HOUR = 13

N_LANES = 4
MIN_VEHICLES_PER_DAY = 150
MAX_VEHICLES_PER_DAY = 220

OPTIMISATION_SLOT_MINUTES = 15

VEHICLE_TYPE_PROBABILITIES = {
    "passenger_car": 0.58,
    "motorcycle": 0.10,
    "light_commercial": 0.18,
    "heavy_vehicle": 0.08,
    "electric_vehicle": 0.06,
}

SERVICE_DURATION_PARAMETERS = {
    "motorcycle": {"mean": 7, "std": 2, "min": 4, "max": 14},
    "passenger_car": {"mean": 11, "std": 3, "min": 6, "max": 20},
    "light_commercial": {"mean": 15, "std": 4, "min": 8, "max": 28},
    "heavy_vehicle": {"mean": 22, "std": 5, "min": 12, "max": 35},
    "electric_vehicle": {"mean": 14, "std": 3, "min": 8, "max": 24},
}

NO_SHOW_PROBABILITY = 0.06

ARRIVAL_NOISE_PROBABILITIES = {
    "early": 0.28,
    "on_time": 0.47,
    "late": 0.25,
}

PLOT_FILES = {
    "hourly_arrivals_baseline": OUTPUTS_DIR / "hourly_arrivals_baseline.png",
    "waiting_time_comparison": OUTPUTS_DIR / "waiting_time_comparison.png",
    "lane_utilisation_comparison": OUTPUTS_DIR / "lane_utilisation_comparison.png",
    "waiting_time_distribution": OUTPUTS_DIR / "waiting_time_distribution.png",
}
