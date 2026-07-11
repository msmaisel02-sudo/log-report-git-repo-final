There is an Apache-style access log at `/app/access.log`.

Parse the log and write a JSON summary report to `/app/report.json` containing
exactly these fields:

1. `total_requests` (integer) — the total number of log lines (requests) in the file.
2. `unique_ips` (integer) — the number of distinct client IP addresses that appear.
3. `top_path` (string) — the single request path (e.g. `/index.html`) that appears
   most often. If there is a tie, any of the tied paths is acceptable.

Example output:

```json
{"total_requests": 6, "unique_ips": 3, "top_path": "/index.html"}
```

Save the report at `/app/report.json` before finishing.
