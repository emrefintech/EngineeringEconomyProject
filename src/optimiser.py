"""Simple appointment schedule optimisation heuristic."""

from __future__ import annotations

import numpy as np
import pandas as pd

from config import (
    N_LANES,
    OPTIMISATION_SLOT_MINUTES,
    RANDOM_SEED,
    SERVICE_DURATION_PARAMETERS,
    WORKDAY_END,
    WORKDAY_START,
)
from data_generator import appointment_columns, recalculate_actual_arrivals


def _minutes_from_time(time_text: str) -> int:
    """Convert HH:MM text into minutes after midnight."""
    timestamp = pd.Timestamp(f"2026-01-01 {time_text}")
    return timestamp.hour * 60 + timestamp.minute


def _average_service_duration() -> float:
    """Estimate average service duration from configured vehicle assumptions."""
    means = [params["mean"] for params in SERVICE_DURATION_PARAMETERS.values()]
    return float(np.mean(means))


def _slot_start_minutes(slot_minutes: int) -> np.ndarray:
    """Return appointment slot starts inside the working day."""
    start = _minutes_from_time(WORKDAY_START)
    end = _minutes_from_time(WORKDAY_END)
    return np.arange(start, end, slot_minutes)


def optimise_appointments(
    baseline_df: pd.DataFrame,
    n_lanes: int = N_LANES,
    slot_minutes: int = OPTIMISATION_SLOT_MINUTES,
    seed: int = RANDOM_SEED,
) -> pd.DataFrame:
    """Redistribute appointments across slots using a transparent capacity heuristic.

    The method preserves total demand and vehicle type distribution because it
    only changes appointment timestamps. It assigns each day to a smoother slot
    plan, with slightly more bookings allowed outside lunch.
    """
    rng = np.random.default_rng(seed)
    appointment_df = baseline_df[appointment_columns()].copy()
    appointment_df["appointment_time"] = pd.to_datetime(appointment_df["appointment_time"])
    appointment_df["scenario"] = "optimised"

    slot_starts = _slot_start_minutes(slot_minutes)
    average_service = _average_service_duration()
    base_slot_capacity = max(1, int(np.floor((n_lanes * slot_minutes) / average_service)))

    optimised_rows = []
    for day, day_df in appointment_df.groupby("day", sort=True):
        date = day_df["appointment_time"].iloc[0].normalize()
        shuffled = day_df.sample(frac=1, random_state=seed + int(day)).reset_index(drop=True)

        slot_weights = []
        for minute in slot_starts:
            hour = minute // 60
            if 12 <= hour < 13:
                slot_weights.append(0.70)
            elif hour in (8, 16):
                slot_weights.append(0.90)
            else:
                slot_weights.append(1.05)

        slot_weights_array = np.array(slot_weights, dtype=float)
        total_vehicles = len(shuffled)
        raw_counts = total_vehicles * slot_weights_array / slot_weights_array.sum()
        slot_counts = np.floor(raw_counts).astype(int)

        remainder = total_vehicles - int(slot_counts.sum())
        if remainder > 0:
            fractional_order = np.argsort(raw_counts - slot_counts)[::-1]
            for slot_index in fractional_order[:remainder]:
                slot_counts[slot_index] += 1

        # Keep per-slot bookings explainably close to operating capacity.
        soft_cap = max(base_slot_capacity + 2, int(np.ceil(total_vehicles / len(slot_starts))) + 2)
        while slot_counts.max() > soft_cap:
            overloaded = int(np.argmax(slot_counts))
            underloaded = int(np.argmin(slot_counts))
            slot_counts[overloaded] -= 1
            slot_counts[underloaded] += 1

        row_index = 0
        for slot_start, count in zip(slot_starts, slot_counts):
            for _ in range(int(count)):
                if row_index >= len(shuffled):
                    break
                row = shuffled.iloc[row_index].copy()
                offset = int(rng.integers(0, slot_minutes))
                row["appointment_time"] = date + pd.Timedelta(minutes=int(slot_start) + offset)
                optimised_rows.append(row.to_dict())
                row_index += 1

    optimised_df = pd.DataFrame(optimised_rows)
    optimised_df = optimised_df.sort_values(["day", "appointment_time"]).reset_index(drop=True)
    return recalculate_actual_arrivals(optimised_df)
