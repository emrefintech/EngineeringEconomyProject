"""Synthetic data generation for a vehicle inspection station."""

from __future__ import annotations

from datetime import datetime

import numpy as np
import pandas as pd

from config import (
    ARRIVAL_NOISE_PROBABILITIES,
    MAX_VEHICLES_PER_DAY,
    MIN_VEHICLES_PER_DAY,
    N_WORKING_DAYS,
    NO_SHOW_PROBABILITY,
    RANDOM_SEED,
    SERVICE_DURATION_PARAMETERS,
    START_DATE,
    VEHICLE_TYPE_PROBABILITIES,
    WORKDAY_END,
    WORKDAY_START,
)


def _working_days(start_date: str, n_days: int) -> list[pd.Timestamp]:
    """Return the first n weekdays from the given start date."""
    days: list[pd.Timestamp] = []
    current_day = pd.Timestamp(start_date)

    while len(days) < n_days:
        if current_day.weekday() < 5:
            days.append(current_day)
        current_day += pd.Timedelta(days=1)

    return days


def _minutes_from_time(time_text: str) -> int:
    """Convert HH:MM text into minutes after midnight."""
    parsed = datetime.strptime(time_text, "%H:%M")
    return parsed.hour * 60 + parsed.minute


def _baseline_appointment_minute(rng: np.random.Generator) -> int:
    """Sample an uneven baseline appointment minute within the working day."""
    start_minute = _minutes_from_time(WORKDAY_START)
    end_minute = _minutes_from_time(WORKDAY_END)

    # Mixture distribution: two booking peaks and a smaller background demand.
    component = rng.choice(
        ["morning_peak", "afternoon_peak", "background", "lunch_low"],
        p=[0.37, 0.34, 0.22, 0.07],
    )

    if component == "morning_peak":
        minute = rng.normal(10 * 60, 38)
    elif component == "afternoon_peak":
        minute = rng.normal(15 * 60, 42)
    elif component == "lunch_low":
        minute = rng.normal(12 * 60 + 30, 25)
    else:
        minute = rng.uniform(start_minute, end_minute)

    minute = int(np.clip(round(minute / 5) * 5, start_minute, end_minute - 1))
    return minute


def _service_duration(vehicle_type: str, rng: np.random.Generator) -> int:
    """Sample a positive service duration for the given vehicle type."""
    params = SERVICE_DURATION_PARAMETERS[vehicle_type]
    sampled = rng.normal(params["mean"], params["std"])
    return int(np.clip(round(sampled), params["min"], params["max"]))


def _arrival_delay_minutes(rng: np.random.Generator) -> int:
    """Sample arrival delay where negative values mean early arrivals."""
    behaviour = rng.choice(
        list(ARRIVAL_NOISE_PROBABILITIES.keys()),
        p=list(ARRIVAL_NOISE_PROBABILITIES.values()),
    )

    if behaviour == "early":
        return -int(rng.integers(2, 16))
    if behaviour == "late":
        return int(min(rng.gamma(shape=2.0, scale=7.0), 45))
    return int(rng.integers(-3, 6))


APPOINTMENT_COLUMN_ORDER = [
    "vehicle_id",
    "day",
    "appointment_time",
    "actual_arrival_time",
    "vehicle_type",
    "expected_service_duration_min",
    "no_show",
    "arrival_delay_minutes",
    "late_minutes",
    "scenario",
]


def recalculate_actual_arrivals(df: pd.DataFrame) -> pd.DataFrame:
    """Recalculate actual arrivals from appointment time and stored delay."""
    recalculated_df = df.copy()
    recalculated_df["appointment_time"] = pd.to_datetime(recalculated_df["appointment_time"])
    recalculated_df["actual_arrival_time"] = recalculated_df["appointment_time"] + pd.to_timedelta(
        recalculated_df["arrival_delay_minutes"], unit="m"
    )
    recalculated_df.loc[recalculated_df["no_show"], "actual_arrival_time"] = pd.NaT
    recalculated_df["late_minutes"] = np.where(
        recalculated_df["no_show"],
        np.nan,
        np.maximum(recalculated_df["arrival_delay_minutes"], 0),
    )
    return recalculated_df[APPOINTMENT_COLUMN_ORDER]


def add_arrival_noise(df: pd.DataFrame, seed: int = RANDOM_SEED) -> pd.DataFrame:
    """Add no-show and reusable arrival-delay behaviour to an appointment schedule."""
    rng = np.random.default_rng(seed)
    noisy_df = df.copy()

    noisy_df["no_show"] = rng.random(len(noisy_df)) < NO_SHOW_PROBABILITY
    noisy_df["arrival_delay_minutes"] = np.array(
        [_arrival_delay_minutes(rng) for _ in range(len(noisy_df))]
    )

    return recalculate_actual_arrivals(noisy_df)


def appointment_columns() -> list[str]:
    """Return the canonical appointment-data column order."""
    return [
        "vehicle_id",
        "day",
        "appointment_time",
        "actual_arrival_time",
        "vehicle_type",
        "expected_service_duration_min",
        "no_show",
        "arrival_delay_minutes",
        "late_minutes",
        "scenario",
    ]


def generate_baseline_data(seed: int = RANDOM_SEED) -> pd.DataFrame:
    """Generate synthetic baseline appointment data for one inspection station."""
    rng = np.random.default_rng(seed)
    working_days = _working_days(START_DATE, N_WORKING_DAYS)
    rows = []
    vehicle_counter = 1

    vehicle_types = list(VEHICLE_TYPE_PROBABILITIES.keys())
    vehicle_probabilities = list(VEHICLE_TYPE_PROBABILITIES.values())

    for day_index, date in enumerate(working_days, start=1):
        vehicles_today = int(rng.integers(MIN_VEHICLES_PER_DAY, MAX_VEHICLES_PER_DAY + 1))

        for _ in range(vehicles_today):
            vehicle_type = rng.choice(vehicle_types, p=vehicle_probabilities)
            appointment_minute = _baseline_appointment_minute(rng)
            appointment_time = date + pd.Timedelta(minutes=appointment_minute)

            rows.append(
                {
                    "vehicle_id": f"V{vehicle_counter:05d}",
                    "day": day_index,
                    "appointment_time": appointment_time,
                    "vehicle_type": vehicle_type,
                    "expected_service_duration_min": _service_duration(vehicle_type, rng),
                    "scenario": "baseline",
                }
            )
            vehicle_counter += 1

    baseline_df = pd.DataFrame(rows)
    return add_arrival_noise(baseline_df, seed=seed + 1000)


def save_synthetic_data(df: pd.DataFrame, path) -> None:
    """Save synthetic appointment data as CSV."""
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
