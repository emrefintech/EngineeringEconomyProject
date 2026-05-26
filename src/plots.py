"""Matplotlib chart generation for QueueTwin outputs."""

from __future__ import annotations

import matplotlib.pyplot as plt
import pandas as pd

from config import PLOT_FILES


def plot_hourly_arrivals_baseline(baseline_df: pd.DataFrame, output_path=PLOT_FILES["hourly_arrivals_baseline"]) -> None:
    """Plot baseline hourly appointment and arrival volume."""
    baseline = baseline_df.copy()
    baseline["appointment_time"] = pd.to_datetime(baseline["appointment_time"])
    baseline["actual_arrival_time"] = pd.to_datetime(baseline["actual_arrival_time"])

    active_arrivals = baseline.loc[~baseline["no_show"]].copy()
    appointment_counts = baseline.groupby(baseline["appointment_time"].dt.hour).size()
    arrival_counts = active_arrivals.groupby(active_arrivals["actual_arrival_time"].dt.hour).size()
    hours = list(range(8, 18))

    plt.figure(figsize=(9, 5))
    plt.plot(hours, [appointment_counts.get(hour, 0) for hour in hours], marker="o", label="Appointments")
    plt.plot(hours, [arrival_counts.get(hour, 0) for hour in hours], marker="o", label="Actual arrivals")
    plt.title("Baseline Hourly Appointment and Arrival Volume")
    plt.xlabel("Hour of Day")
    plt.ylabel("Number of Vehicles")
    plt.xticks(hours)
    plt.grid(axis="y", alpha=0.3)
    plt.legend()
    plt.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path, dpi=150)
    plt.close()


def plot_waiting_time_comparison(summary_metrics: pd.DataFrame, output_path=PLOT_FILES["waiting_time_comparison"]) -> None:
    """Plot average, median, and p90 waiting-time comparison."""
    metrics = summary_metrics.set_index("scenario")
    metric_columns = [
        "average_waiting_time_min",
        "median_waiting_time_min",
        "p90_waiting_time_min",
    ]
    labels = ["Average", "Median", "90th Percentile"]

    chart_data = metrics.loc[["baseline", "optimised"], metric_columns].T
    chart_data.index = labels

    ax = chart_data.plot(kind="bar", figsize=(8, 5), color=["#4C78A8", "#59A14F"])
    ax.set_title("Waiting Time Comparison")
    ax.set_xlabel("Metric")
    ax.set_ylabel("Waiting Time (minutes)")
    ax.grid(axis="y", alpha=0.3)
    plt.xticks(rotation=0)
    plt.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path, dpi=150)
    plt.close()


def plot_lane_utilisation_comparison(
    summary_metrics: pd.DataFrame, output_path=PLOT_FILES["lane_utilisation_comparison"]
) -> None:
    """Plot average lane utilisation comparison."""
    plt.figure(figsize=(7, 5))
    plt.bar(
        summary_metrics["scenario"],
        summary_metrics["average_lane_utilisation"] * 100,
        color=["#4C78A8", "#59A14F"],
    )
    plt.title("Average Lane Utilisation Comparison")
    plt.xlabel("Scenario")
    plt.ylabel("Average Lane Utilisation (%)")
    plt.ylim(0, max(100, summary_metrics["average_lane_utilisation"].max() * 115))
    plt.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path, dpi=150)
    plt.close()


def plot_waiting_time_distribution(events_df: pd.DataFrame, output_path=PLOT_FILES["waiting_time_distribution"]) -> None:
    """Plot waiting time distributions for both scenarios."""
    baseline_wait = events_df.loc[events_df["scenario"] == "baseline", "waiting_time_min"]
    optimised_wait = events_df.loc[events_df["scenario"] == "optimised", "waiting_time_min"]

    plt.figure(figsize=(9, 5))
    plt.hist(baseline_wait, bins=30, alpha=0.65, label="Baseline", color="#4C78A8")
    plt.hist(optimised_wait, bins=30, alpha=0.65, label="Optimised", color="#59A14F")
    plt.title("Waiting Time Distribution")
    plt.xlabel("Waiting Time (minutes)")
    plt.ylabel("Number of Vehicles")
    plt.grid(axis="y", alpha=0.3)
    plt.legend()
    plt.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path, dpi=150)
    plt.close()


def create_all_plots(baseline_df: pd.DataFrame, events_df: pd.DataFrame, summary_metrics: pd.DataFrame) -> None:
    """Create all required output charts."""
    plot_hourly_arrivals_baseline(baseline_df)
    plot_waiting_time_comparison(summary_metrics)
    plot_lane_utilisation_comparison(summary_metrics)
    plot_waiting_time_distribution(events_df)
