"""Digital twin queue simulation for a multi-lane inspection station."""

from __future__ import annotations

import numpy as np
import pandas as pd

from config import N_LANES, WORKDAY_END, WORKDAY_START


def _workday_bounds(date: pd.Timestamp) -> tuple[pd.Timestamp, pd.Timestamp]:
    """Return start and end timestamps for the station workday."""
    start = pd.Timestamp(f"{date.date()} {WORKDAY_START}")
    end = pd.Timestamp(f"{date.date()} {WORKDAY_END}")
    return start, end


def simulate_queue(df: pd.DataFrame, n_lanes: int = N_LANES) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Simulate a first-come, earliest-available-lane queue.

    No-show vehicles are excluded from queue processing. The returned events
    dataframe contains one row per processed vehicle. The lane summary contains
    utilisation by lane and day.
    """
    active = df.loc[~df["no_show"]].copy()
    active["appointment_time"] = pd.to_datetime(active["appointment_time"])
    active["actual_arrival_time"] = pd.to_datetime(active["actual_arrival_time"])
    active = active.sort_values(["day", "actual_arrival_time", "appointment_time"]).reset_index(drop=True)

    simulated_rows = []
    utilisation_rows = []

    for day, day_df in active.groupby("day", sort=True):
        date = day_df["appointment_time"].iloc[0].normalize()
        workday_start, workday_end = _workday_bounds(date)
        lane_available_times = [workday_start for _ in range(n_lanes)]
        lane_busy_minutes = np.zeros(n_lanes, dtype=float)

        for _, row in day_df.iterrows():
            earliest_lane = min(range(n_lanes), key=lambda lane: lane_available_times[lane])
            lane_ready_time = lane_available_times[earliest_lane]

            inspection_start = max(row["actual_arrival_time"], lane_ready_time)
            waiting_minutes = (inspection_start - row["actual_arrival_time"]).total_seconds() / 60
            service_minutes = float(row["expected_service_duration_min"])
            inspection_end = inspection_start + pd.Timedelta(minutes=service_minutes)

            lane_available_times[earliest_lane] = inspection_end
            lane_busy_minutes[earliest_lane] += service_minutes

            simulated_rows.append(
                {
                    **row.to_dict(),
                    "lane_id": earliest_lane + 1,
                    "inspection_start_time": inspection_start,
                    "inspection_end_time": inspection_end,
                    "waiting_time_min": waiting_minutes,
                    "queue_pressure_hour": row["actual_arrival_time"].hour,
                }
            )

        workday_minutes = (workday_end - workday_start).total_seconds() / 60
        for lane_index, busy_minutes in enumerate(lane_busy_minutes, start=1):
            utilisation_rows.append(
                {
                    "scenario": day_df["scenario"].iloc[0],
                    "day": day,
                    "lane_id": lane_index,
                    "busy_minutes": busy_minutes,
                    "available_minutes": workday_minutes,
                    "lane_utilisation": min(busy_minutes / workday_minutes, 1.0),
                }
            )

    simulated_df = pd.DataFrame(simulated_rows)
    lane_summary_df = pd.DataFrame(utilisation_rows)
    return simulated_df, lane_summary_df
