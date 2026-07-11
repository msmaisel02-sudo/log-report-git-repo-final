import json
import re
from collections import Counter
from pathlib import Path

REPORT_PATH = Path("/app/report.json")
LOG_PATH = Path("/app/access.log")


def _expected_stats():
    """Recompute the expected stats directly from the log, so the test
    doesn't rely on hardcoded numbers that could drift from the fixture."""
    paths, ips, total = Counter(), set(), 0
    with open(LOG_PATH) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            total += 1
            ips.add(line.split()[0])
            m = re.search(r'"(?:GET|POST|PUT|DELETE|HEAD|PATCH) (\S+) ', line)
            if m:
                paths[m.group(1)] += 1
    top_count = paths.most_common(1)[0][1]
    acceptable_top_paths = {p for p, c in paths.items() if c == top_count}
    return total, len(ips), acceptable_top_paths


def test_report_exists():
    """The agent produced a report file."""
    assert REPORT_PATH.exists(), "no report.json found at /app/report.json"


def test_report_is_valid_json():
    """The report is parseable JSON."""
    try:
        json.loads(REPORT_PATH.read_text())
    except json.JSONDecodeError as e:
        raise AssertionError(f"report.json is not valid JSON: {e}")


def test_report_has_required_fields():
    """The report contains all required keys with the right types."""
    data = json.loads(REPORT_PATH.read_text())
    assert isinstance(data.get("total_requests"), int), "total_requests missing or not an int"
    assert isinstance(data.get("unique_ips"), int), "unique_ips missing or not an int"
    assert isinstance(data.get("top_path"), str), "top_path missing or not a string"


def test_report_values_are_correct():
    """The reported values match what's actually in the log (the real outcome,
    not just that some file was created)."""
    data = json.loads(REPORT_PATH.read_text())
    exp_total, exp_ips, exp_top_paths = _expected_stats()

    assert data["total_requests"] == exp_total, (
        f"total_requests: expected {exp_total}, got {data['total_requests']}"
    )
    assert data["unique_ips"] == exp_ips, (
        f"unique_ips: expected {exp_ips}, got {data['unique_ips']}"
    )
    assert data["top_path"] in exp_top_paths, (
        f"top_path: expected one of {sorted(exp_top_paths)}, got {data['top_path']!r}"
    )
