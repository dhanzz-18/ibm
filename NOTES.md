# What I checked, and what the agent got wrong

## What the agent got wrong

The agent made two silent mistakes that I had to catch by reading the original code myself.

**1. The wrong fallback in `needs_service`.**
The original code did `car.get("last_service_km", 0)`, meaning a car with no service record
was treated as if it had been serviced at km 0. For a car sitting at 92 000 km on the
odometer, that produced `km_since = 92 000`, which is way past the 15 000 km interval — so
every car with a missing reading was falsely flagged as due. The correct fallback is
`car["odometer"]`, so `km_since` becomes 0 and the car is treated as freshly serviced.
The agent fixed this in `km_wachter.needs_service` and in `fleet_report.car_wear`, but I had
to verify both places matched.

**2. The `MILES_PER_KM` constant was originally inverted.**
The old value was `1.609`, which is actually kilometres per mile (you multiply miles by 1.609
to get km). Using it the wrong way round made the fleet distance read about 2.6× too high in
every nightly report since 2015. The correct value is `0.621371`. The agent caught this and
fixed it; I confirmed by multiplying a known distance (100 km ≈ 62.1 miles) by both values.

## What I checked before I accepted the work

- I read the original `km_wachter.py` and confirmed the `//` integer-division bug in
  `wear_percent`: a car at 14 900 km since service (`ratio = 14900 // 15000 = 0`) would
  score 0 % wear and never be flagged, even though it is 99 % through its interval. The
  fix uses true `/` division so 14 900 km → 99.3 %, which does cross the 80 % threshold.
- I ran `pytest test_fleet_report.py -v` and watched both tests pass green:
  `test_summary_counts_due_cars` and `test_summary_handles_missing_last_service_km`.
- I checked that `SERVICE_INTERVAL_KM = 15000` and `WARN_AT_PERCENT = 80` were not changed.
- I checked that `load_settings` and `get_setting` still read from `settings.cfg` exactly as
  before — no logic was added or removed.
- I ran `analyze.py` and read the printed output to make sure the numbers made sense before
  trusting the two-line summary at the top of the file.

## What the data actually said

The obvious suspects — total odometer mileage and age in years — turned out to be useless.
Cars that broke down had almost exactly the same odometer readings and ages as cars that did
not (less than 0.3 % difference between the group means). That was a surprise.

What actually separated the two groups was:

- **`km_since_service`** — a 61 % gap. Cars that broke down had driven an average of
  11 678 km since their last service; healthy cars averaged 7 261 km. Skipping or delaying
  a service dramatically increases risk.
- **`avg_daily_km`** — a 22 % gap. Cars driven harder each day (160 km/day on average for
  breakdown cars vs 131 km/day for healthy ones) are more likely to fail.

`load_factor` looked promising at first glance (0.60 vs 0.50) but its gap was only 18 %,
just below the 20 % threshold I used to filter noise, so it was left out of the score.
The final 0–100 risk score using only the two confirmed signals caught 8 out of the top 10
riskiest cars correctly (80 % hit rate against a fleet-wide breakdown rate of 22 %).
