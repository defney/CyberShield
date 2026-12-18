"""
Run the detection engine over a JSON Lines log file and print the alerts.

Usage:
    python run_detection.py <path-to-log-file>
"""

import json
import sys
from pathlib import Path

from detection.engine import Alert, DetectionEngine

SEVERITY_ICONS = {"low": "🟢", "medium": "🟡", "high": "🟠", "critical": "🔴"}


def print_alert(alert: Alert) -> None:
    icon = SEVERITY_ICONS.get(alert.severity, "⚪")
    print(
        f"{icon} [{alert.severity.upper():8}] {alert.risk_score:3}/100  "
        f"{alert.rule:18} {alert.source_ip:15} "
        f"{alert.timestamp:%H:%M:%S}  {alert.description}"
    )


def main() -> None:
        # When output is piped, Windows falls back to a legacy encoding (cp1252)
    # that cannot print emojis. Force UTF-8 so the output works everywhere.
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) != 2:
        print("Usage: python run_detection.py <path-to-log-file>")
        sys.exit(1)

    log_path = Path(sys.argv[1])
    if not log_path.exists():
        print(f"Log file not found: {log_path}")
        sys.exit(1)

    engine = DetectionEngine()
    total_events = 0
    total_alerts = 0

    with log_path.open(encoding="utf-8") as f:
        for line_number, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue  # skip empty lines

            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                print(f"Skipping invalid JSON on line {line_number}")
                continue

            total_events += 1
            for alert in engine.process(event):
                total_alerts += 1
                print_alert(alert)

    print(f"\nAnalyzed {total_events} events, raised {total_alerts} alerts.")


if __name__ == "__main__":
    main()