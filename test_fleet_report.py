# test_fleet_report.py
from fleet_report import fleet_summary

SAMPLE = [
    {"id": "VOS-4471", "odometer": 14900, "last_service_km": 0},
    {"id": "VOS-2210", "odometer": 48400, "last_service_km": 45000},
]


def test_summary_counts_due_cars():
    # Only VOS-4471 is nearly worn, so exactly one car is due.
    assert fleet_summary(SAMPLE)["due"] == 1


def test_summary_handles_missing_last_service_km():
    # A car with no last_service_km must not raise a KeyError; it should be
    # treated as freshly serviced (0 % wear) and not counted as due.
    fleet_with_gap = [
        {"id": "VOS-7788", "odometer": 92000},   # no last_service_km key
        {"id": "VOS-2210", "odometer": 48400, "last_service_km": 45000},
    ]
    result = fleet_summary(fleet_with_gap)
    assert result["due"] == 0           # VOS-7788 is not falsely flagged
    assert result["count"] == 2         # both cars appear in the summary
