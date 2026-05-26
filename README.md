# QueueTwin: AI-Supported Queue Optimisation for Vehicle Inspection Stations

## 1. Project Overview

QueueTwin is a Python-based academic prototype for simulating and improving appointment flow in vehicle inspection stations. The project creates a synthetic digital twin of a Turkish vehicle inspection station with multiple inspection lanes, different vehicle types, appointment peaks, late arrivals, early arrivals, no-shows, and variable service durations.

The prototype compares a baseline appointment schedule with an optimised schedule produced by a simple data-driven heuristic. It does not currently train a machine learning model. Instead, it uses an explainable decision-support approach that can become a foundation for future AI-supported prediction modules.

## 2. Problem Statement

Vehicle inspection stations can experience long waiting times when appointments are unevenly distributed across the day. Morning and afternoon peaks can overload inspection lanes, while other periods may remain underused. Late arrivals, no-shows, different vehicle types, and variable inspection durations make the queue harder to manage.

Long queues reduce user satisfaction, increase operational pressure, and make station resources less predictable. A decision-support prototype can help show how appointment redistribution may reduce bottlenecks before making operational changes in the real world.

## 3. Proposed Solution

QueueTwin combines synthetic data generation, queue simulation, and a simple appointment optimisation heuristic. The digital twin simulates how vehicles move through a multi-lane inspection station and calculates waiting times, inspection start times, inspection end times, lane utilisation, and overtime.

The optimisation component spreads appointment demand more evenly across 15-minute slots. It reduces excessive peak-period booking and moves appointments into underused slots while preserving the total number of vehicles, no-show behaviour, arrival-delay behaviour, and vehicle type mix. The optimiser is a transparent heuristic selected specifically for explainability and academic prototyping.

## 4. Prototype Scope

This is a synthetic-data heuristic and data-driven decision-support prototype, not a production system. It is designed to be readable, reproducible, and easy to explain in an industrial engineering or engineering economy project. The project does not use real personal data, external APIs, external databases, or heavy frameworks.

QueueTwin currently does not train an ML model. Its transparent optimiser is intentionally simple so the assumptions, logic, and results can be explained clearly in an academic setting. The same structure could later support AI-assisted demand prediction, no-show prediction, or service-duration prediction modules.

## 5. Methodology

**Synthetic data generation:** The system generates at least 20 working days of vehicle inspection appointments. Daily demand varies between approximately 150 and 220 vehicles. Vehicle types include passenger cars, motorcycles, light commercial vehicles, heavy vehicles, and electric vehicles.

**Queue simulation:** Vehicles are processed based on actual arrival time. If all inspection lanes are busy, a vehicle waits until the earliest lane becomes available. No-show vehicles are excluded from queue processing.

**Appointment optimisation heuristic:** The working day is divided into 15-minute appointment slots. Slot capacity is estimated from the number of lanes and expected service durations. Demand is redistributed to reduce overloaded peak periods. The optimiser changes appointment times only; no-show and arrival-delay behaviour are preserved from the baseline scenario for a fair comparison.

**Baseline vs optimised comparison:** Both scenarios are simulated with the same digital twin logic. The project compares waiting time, queue pressure, and utilisation metrics.

## 6. Repository Structure

```text
queue-twin-vehicle-inspection/
├── README.md
├── requirements.txt
├── .gitignore
├── data/
│   └── synthetic_vehicle_inspection_data.csv
├── outputs/
│   ├── hourly_arrivals_baseline.png
│   ├── waiting_time_comparison.png
│   ├── lane_utilisation_comparison.png
│   ├── waiting_time_distribution.png
│   ├── summary_metrics.csv
│   └── optimisation_summary.txt
├── src/
│   ├── __init__.py
│   ├── config.py
│   ├── data_generator.py
│   ├── queue_simulator.py
│   ├── optimiser.py
│   ├── metrics.py
│   ├── plots.py
│   └── main.py
└── notebooks/
    └── queue_twin_prototype.ipynb
```

## 7. How to Run

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the complete prototype:

```bash
python src/main.py
```

Expected terminal output:

```text
QueueTwin prototype completed successfully.
Synthetic data saved to data/synthetic_vehicle_inspection_data.csv
Metrics saved to outputs/summary_metrics.csv
Charts saved to outputs/
```

## 8. Outputs

The pipeline generates:

- `data/synthetic_vehicle_inspection_data.csv`: synthetic baseline appointment dataset
- `outputs/summary_metrics.csv`: baseline and optimised performance comparison
- `outputs/optimisation_summary.txt`: plain-English interpretation of the results
- `outputs/hourly_arrivals_baseline.png`: baseline hourly appointment and arrival volume
- `outputs/waiting_time_comparison.png`: average, median, and 90th percentile waiting time comparison
- `outputs/lane_utilisation_comparison.png`: average lane utilisation comparison
- `outputs/waiting_time_distribution.png`: waiting time distribution for both scenarios

## 9. Key Metrics

QueueTwin calculates:

- Total vehicles processed
- Average waiting time
- Median waiting time
- 90th percentile waiting time
- Maximum waiting time
- Average lane utilisation
- Peak hour queue pressure
- Percentage of vehicles waiting more than 30 minutes
- Latest inspection end time
- Average overtime minutes per day
- Maximum overtime minutes
- Percentage of vehicles finished after workday end

## 10. Responsible Data Usage

This project uses synthetic data only. No real personal data, licence plate data, customer names, appointment records, or station records are used. The prototype follows a privacy-preserving design and is intended as a decision-support tool. It should not be treated as an automatic final authority for operational decisions.

## 11. Limitations

- The assumptions are synthetic and simplified.
- No real station appointment or event-log data is used.
- Human arrival behaviour is represented with simple probability distributions.
- Service duration modelling is based on vehicle type only.
- The optimiser is a transparent heuristic, not a production-grade optimisation engine.
- No ML model is currently trained in this prototype.
- Future AI-supported prediction modules would require real historical validation data.
- Real-world deployment would require validation with historical operational data.

## 12. Future Work

Future development could include:

- Real historical appointment data
- Process mining from station event logs
- Advanced demand prediction
- Station network-level digital twin simulation
- Dashboard or API integration
- More detailed staff scheduling and lane assignment rules

## 13. Academic Use Disclosure

This prototype was developed as part of an academic project. AI-assisted coding support may have been used to accelerate implementation, documentation, and prototyping. The methodology, assumptions, and results should be reviewed critically before academic submission.
