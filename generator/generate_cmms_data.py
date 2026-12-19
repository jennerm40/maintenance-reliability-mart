"""Generate synthetic CMMS data for the Maintenance Reliability Mart.

Seeded and reproducible. Standard library only, so it runs anywhere:
    python generate_cmms_data.py

Writes assets.csv, technicians.csv, work_orders.csv and
downtime_events.csv into ./data/raw/ (created if missing).

Deliberate messiness for the modelling layer to handle:
- ~1.5% duplicate work-order rows
- ~8% of breakdowns with a missing failure_mode
- a few completed_at timestamps before created_at (late/typo entries)
No employer data is used anywhere; every value is invented here.
"""
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

SEED = 42
START = datetime(2023, 1, 1)
END = datetime(2025, 12, 31)
OUT = Path(__file__).resolve().parents[1] / "data" / "raw"

ASSET_TYPES = ["press", "robot_cell", "conveyor", "cnc_machine",
               "paint_booth", "compressor", "forklift", "oven"]
AREAS = ["body_shop", "paint", "trim_final", "powertrain", "logistics"]
FAILURE_MODES = ["bearing_wear", "sensor_fault", "hydraulic_leak",
                 "electrical_trip", "belt_failure", "overheating",
                 "software_fault", "tooling_damage"]
# A few modes dominate downtime, so the Pareto has a real shape.
MODE_WEIGHTS = [22, 18, 14, 12, 10, 9, 8, 7]
SKILL_GROUPS = ["mechanical", "electrical", "controls", "multi_skilled"]


def main() -> None:
    rng = random.Random(SEED)
    OUT.mkdir(parents=True, exist_ok=True)

    assets = []
    for i in range(1, 61):
        assets.append({
            "asset_id": f"A{i:03d}",
            "asset_type": rng.choice(ASSET_TYPES),
            "area": rng.choice(AREAS),
            "install_date": (START - timedelta(days=rng.randint(365, 3650))).date(),
            "criticality": rng.choices(["A", "B", "C"], weights=[2, 5, 3])[0],
            # Hidden reliability: some assets are simply worse than others.
            "_mtbf_days": rng.choice([18, 30, 45, 70, 110]),
        })

    technicians = [{
        "technician_id": f"T{i:02d}",
        "shift": rng.choice(["days", "lates", "nights"]),
        "skill_group": rng.choice(SKILL_GROUPS),
    } for i in range(1, 25)]

    work_orders, downtime = [], []
    wo_id = ev_id = 0
    day = START
    while day <= END:
        for asset in assets:
            # Preventive maintenance: roughly monthly, sometimes late.
            if day.day == 1 and rng.random() < 0.9:
                wo_id += 1
                due = day + timedelta(days=rng.randint(0, 27))
                late = rng.random() < 0.22
                done = due + timedelta(days=rng.randint(8, 25) if late
                                       else rng.randint(-3, 7))
                work_orders.append({
                    "work_order_id": f"WO{wo_id:06d}", "asset_id": asset["asset_id"],
                    "type": "PM", "priority": "P3", "created_at": due,
                    "scheduled_for": due, "completed_at": done,
                    "status": "completed", "failure_mode": "",
                    "technician_id": rng.choice(technicians)["technician_id"],
                })
            # Breakdowns arrive as a Poisson-ish process per asset.
            if rng.random() < 1 / asset["_mtbf_days"]:
                wo_id += 1
                ev_id += 1
                mode = rng.choices(FAILURE_MODES, weights=MODE_WEIGHTS)[0]
                repair_h = round(rng.lognormvariate(1.2, 0.8), 2) # right-skewed
                created = day + timedelta(hours=rng.randint(0, 23))
                work_orders.append({
                    "work_order_id": f"WO{wo_id:06d}", "asset_id": asset["asset_id"],
                    "type": "breakdown",
                    "priority": rng.choices(["P1", "P2", "P3"], weights=[3, 5, 2])[0],
                    "created_at": created, "scheduled_for": created,
                    "completed_at": created + timedelta(hours=repair_h),
                    "status": "completed",
                    "failure_mode": "" if rng.random() < 0.08 else mode,
                    "technician_id": rng.choice(technicians)["technician_id"],
                })
                downtime.append({
                    "event_id": f"DT{ev_id:06d}", "asset_id": asset["asset_id"],
                    "work_order_id": f"WO{wo_id:06d}", "started_at": created,
                    "ended_at": created + timedelta(hours=repair_h),
                    "planned_flag": "false", "failure_mode": mode,
                })
        day += timedelta(days=1)

    # Messiness: duplicates and a handful of impossible timestamps.
    work_orders += [dict(r) for r in rng.sample(work_orders, k=len(work_orders) // 66)]
    for row in rng.sample(work_orders, k=12):
        row["completed_at"] = row["created_at"] - timedelta(hours=rng.randint(1, 48))
    rng.shuffle(work_orders)

    def write(name, rows, fields):
        with open(OUT / name, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
            w.writeheader()
            w.writerows(rows)
        print(f"{name}: {len(rows):,} rows")

    write("assets.csv", assets,
          ["asset_id", "asset_type", "area", "install_date", "criticality"])
    write("technicians.csv", technicians, ["technician_id", "shift", "skill_group"])
    write("work_orders.csv", work_orders,
          ["work_order_id", "asset_id", "type", "priority", "created_at",
           "scheduled_for", "completed_at", "status", "failure_mode", "technician_id"])
    write("downtime_events.csv", downtime,
          ["event_id", "asset_id", "work_order_id", "started_at", "ended_at",
           "planned_flag", "failure_mode"])


if __name__ == "__main__":
    main()
