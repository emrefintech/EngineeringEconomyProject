"""Metric calculations and summary text for QueueTwin."""

from __future__ import annotations

import pandas as pd

from config import WORKDAY_END


def _workday_end_for_events(events_df: pd.DataFrame) -> pd.Series:
    """Return each event's configured workday-end timestamp."""
    appointment_dates = pd.to_datetime(events_df["appointment_time"]).dt.normalize()
    return pd.to_datetime(appointment_dates.dt.strftime("%Y-%m-%d") + f" {WORKDAY_END}")


def calculate_summary_metrics(events_df: pd.DataFrame, lane_summary_df: pd.DataFrame) -> pd.DataFrame:
    """Calculate scenario-level performance metrics."""
    metrics_rows = []

    for scenario, scenario_events in events_df.groupby("scenario", sort=False):
        scenario_events = scenario_events.copy()
        scenario_events["inspection_end_time"] = pd.to_datetime(scenario_events["inspection_end_time"])
        workday_end = _workday_end_for_events(scenario_events)
        overtime_minutes = (
            (scenario_events["inspection_end_time"] - workday_end).dt.total_seconds() / 60
        ).clip(lower=0)
        daily_overtime = overtime_minutes.groupby(scenario_events["day"]).max()

        lane_utilisation = lane_summary_df.loc[
            lane_summary_df["scenario"] == scenario, "lane_utilisation"
        ].mean()
        hourly_arrivals = scenario_events.groupby(["day", "queue_pressure_hour"]).size()
        peak_hour_pressure = int(hourly_arrivals.max()) if not hourly_arrivals.empty else 0
        latest_end_time = scenario_events["inspection_end_time"].max()

        metrics_rows.append(
            {
                "scenario": scenario,
                "total_vehicles_processed": int(len(scenario_events)),
                "average_waiting_time_min": round(float(scenario_events["waiting_time_min"].mean()), 2),
                "median_waiting_time_min": round(float(scenario_events["waiting_time_min"].median()), 2),
                "p90_waiting_time_min": round(float(scenario_events["waiting_time_min"].quantile(0.90)), 2),
                "maximum_waiting_time_min": round(float(scenario_events["waiting_time_min"].max()), 2),
                "average_lane_utilisation": round(float(lane_utilisation), 3),
                "peak_hour_queue_pressure": peak_hour_pressure,
                "vehicles_waiting_over_30_min_pct": round(
                    float((scenario_events["waiting_time_min"] > 30).mean() * 100), 2
                ),
                "latest_inspection_end_time": latest_end_time.strftime("%Y-%m-%d %H:%M:%S"),
                "average_overtime_minutes_per_day": round(float(daily_overtime.mean()), 2),
                "maximum_overtime_minutes": round(float(overtime_minutes.max()), 2),
                "vehicles_finished_after_workday_end_pct": round(
                    float((overtime_minutes > 0).mean() * 100), 2
                ),
            }
        )

    return pd.DataFrame(metrics_rows)


def create_optimisation_summary(summary_metrics: pd.DataFrame) -> str:
    """Create a plain-English summary for the academic report."""
    indexed = summary_metrics.set_index("scenario")
    baseline_wait = float(indexed.loc["baseline", "average_waiting_time_min"])
    optimised_wait = float(indexed.loc["optimised", "average_waiting_time_min"])
    improvement = ((baseline_wait - optimised_wait) / baseline_wait * 100) if baseline_wait else 0.0

    baseline_p90 = float(indexed.loc["baseline", "p90_waiting_time_min"])
    optimised_p90 = float(indexed.loc["optimised", "p90_waiting_time_min"])
    baseline_over_30 = float(indexed.loc["baseline", "vehicles_waiting_over_30_min_pct"])
    optimised_over_30 = float(indexed.loc["optimised", "vehicles_waiting_over_30_min_pct"])
    baseline_overtime = float(indexed.loc["baseline", "average_overtime_minutes_per_day"])
    optimised_overtime = float(indexed.loc["optimised", "average_overtime_minutes_per_day"])

    return (
        "QueueTwin Optimisation Summary\n"
        "================================\n\n"
        f"Baseline average waiting time: {baseline_wait:.2f} minutes\n"
        f"Optimised average waiting time: {optimised_wait:.2f} minutes\n"
        f"Average waiting time improvement: {improvement:.1f}%\n\n"
        f"Baseline 90th percentile waiting time: {baseline_p90:.2f} minutes\n"
        f"Optimised 90th percentile waiting time: {optimised_p90:.2f} minutes\n"
        f"Vehicles waiting more than 30 minutes fell from {baseline_over_30:.2f}% "
        f"to {optimised_over_30:.2f}%.\n"
        f"Average overtime per day changed from {baseline_overtime:.2f} minutes "
        f"to {optimised_overtime:.2f} minutes.\n\n"
        "Interpretation:\n"
        "The optimised schedule spreads appointment demand more evenly across the "
        "working day. This reduces queue pressure during the morning and afternoon "
        "peaks, so vehicles are less likely to wait for all inspection lanes to become "
        "available. The result is a lower average waiting time and a more stable "
        "service flow.\n\n"
        "Prototype limitations:\n"
        "- The dataset is synthetic and does not include real station records.\n"
        "- Human arrival behaviour is simplified into early, on-time, late, and no-show patterns.\n"
        "- Service duration is modelled with simple vehicle-type assumptions.\n"
        "- The optimiser is an explainable heuristic, not a production-grade scheduling engine.\n"
        "- Real deployment would require validation with historical appointment and event-log data.\n"
    )
