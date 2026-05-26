"""Run the full QueueTwin prototype pipeline."""

from __future__ import annotations

import pandas as pd

from config import (
    DATA_DIR,
    OPTIMISATION_SUMMARY_PATH,
    OUTPUTS_DIR,
    PROJECT_ROOT,
    SUMMARY_METRICS_PATH,
    SYNTHETIC_DATA_PATH,
)
from data_generator import generate_baseline_data, save_synthetic_data
from metrics import calculate_summary_metrics, create_optimisation_summary
from optimiser import optimise_appointments
from plots import create_all_plots
from queue_simulator import simulate_queue


def ensure_directories() -> None:
    """Create project output directories when missing."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)


def run_pipeline() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Generate data, run simulations, calculate metrics, and create outputs."""
    ensure_directories()

    baseline_df = generate_baseline_data()
    save_synthetic_data(baseline_df, SYNTHETIC_DATA_PATH)

    baseline_events, baseline_lane_summary = simulate_queue(baseline_df)

    optimised_df = optimise_appointments(baseline_df)
    optimised_events, optimised_lane_summary = simulate_queue(optimised_df)

    all_events = pd.concat([baseline_events, optimised_events], ignore_index=True)
    all_lane_summary = pd.concat([baseline_lane_summary, optimised_lane_summary], ignore_index=True)

    summary_metrics = calculate_summary_metrics(all_events, all_lane_summary)
    summary_metrics.to_csv(SUMMARY_METRICS_PATH, index=False)

    optimisation_summary = create_optimisation_summary(summary_metrics)
    OPTIMISATION_SUMMARY_PATH.write_text(optimisation_summary, encoding="utf-8")

    create_all_plots(baseline_df, all_events, summary_metrics)

    return baseline_df, optimised_df, summary_metrics


def main() -> None:
    """Command-line entrypoint."""
    run_pipeline()
    print("QueueTwin prototype completed successfully.")
    print(f"Synthetic data saved to {SYNTHETIC_DATA_PATH.relative_to(PROJECT_ROOT).as_posix()}")
    print(f"Metrics saved to {SUMMARY_METRICS_PATH.relative_to(PROJECT_ROOT).as_posix()}")
    print(f"Charts saved to {OUTPUTS_DIR.relative_to(PROJECT_ROOT).as_posix()}/")


if __name__ == "__main__":
    main()
