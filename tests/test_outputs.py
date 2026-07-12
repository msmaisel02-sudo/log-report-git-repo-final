import json
import re
from collections import Counter
from pathlib import Path

REPORT_PATH = Path("/app/report.json")
LOG_PATH = Path("/app/access.log")


def _expected_stats():
    """Recompute expected stats directly from the log so tests don't rely on
    hardcoded numbers that could drift from the fixture."""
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


def test_criterion_1_valid_json_exists():
    """instruction.md criterion 1: a valid JSON object exists at /app/report.json."""
    assert REPORT_PATH.exists(), "no report.json found at /app/report.json"
    try:
        data = json.loads(REPORT_PATH.read_text())
    except json.JSONDecodeError as e:
        raise AssertionError(f"report.json is not valid JSON: {e}")
    assert isinstance(data, dict), "report.json must contain a JSON object"


def test_criterion_2_total_requests():
    """instruction.md criterion 2: total_requests is the correct integer count
    of log lines in access.log."""
    data = json.loads(REPORT_PATH.read_text())
    exp_total, _, _ = _expected_stats()
    assert isinstance(data.get("total_requests"), int), "total_requests missing or not an int"
    assert data["total_requests"] == exp_total, (
        f"total_requests: expected {exp_total}, got {data['total_requests']}"
    )


def test_criterion_3_unique_ips():
    """instruction.md criterion 3: unique_ips is the correct count of distinct
    client IP addresses in access.log."""
    data = json.loads(REPORT_PATH.read_text())
    _, exp_ips, _ = _expected_stats()
    assert isinstance(data.get("unique_ips"), int), "unique_ips missing or not an int"
    assert data["unique_ips"] == exp_ips, (
        f"unique_ips: expected {exp_ips}, got {data['unique_ips']}"
    )


def test_criterion_4_top_path():
    """instruction.md criterion 4: top_path is the most-requested path in
    access.log (any tied path is acceptable)."""
    data = json.loads(REPORT_PATH.read_text())
    _, _, exp_top_paths = _expected_stats()
    assert isinstance(data.get("top_path"), str), "top_path missing or not a string"
    assert data["top_path"] in exp_top_paths, (
        f"top_path: expected one of {sorted(exp_top_paths)}, got {data['top_path']!r}"
    )
