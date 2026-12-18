"""
CyberShield Threat Detection Engine (v1)

The engine receives security events one by one (as dictionaries),
remembers recent activity per source IP and raises an Alert when a rule matches.

The engine does not know where events come from (a file, an API, a queue).
This keeps it easy to test and easy to reuse later in the FastAPI backend.
"""

from collections import defaultdict, deque
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta


# ---------------------------------------------------------------
# Alert: the output of the engine
# ---------------------------------------------------------------
@dataclass
class Alert:
    """A suspicious activity detected by a rule."""

    timestamp: datetime
    rule: str
    severity: str      # "low", "medium", "high" or "critical"
    risk_score: int    # 0-100
    source_ip: str
    description: str

    def to_dict(self) -> dict:
        data = asdict(self)
        data["timestamp"] = self.timestamp.isoformat()
        return data


# ---------------------------------------------------------------
# Rule 1: Brute force
# ---------------------------------------------------------------
class BruteForceRule:
    """
    Too many failed logins from the same IP within a short time window.
    Default: 10 or more failures within 60 seconds.
    """

    name = "brute_force"

    def __init__(self, threshold: int = 10, window_seconds: int = 60):
        self.threshold = threshold
        self.window = timedelta(seconds=window_seconds)
        # source_ip -> timestamps of recent failed logins (the sliding window)
        self.failures: dict[str, deque] = defaultdict(deque)
        # source_ip -> time of the last alert (prevents alert spam)
        self.last_alert: dict[str, datetime] = {}

    def process(self, event: dict) -> Alert | None:
        if event.get("event_type") != "login_failed":
            return None

        ip = event["source_ip"]
        now = event["timestamp"]
        recent = self.failures[ip]

        # Add the new failure and forget failures older than the window
        recent.append(now)
        while now - recent[0] > self.window:
            recent.popleft()

        if len(recent) < self.threshold:
            return None

        # Already alerted for this IP within the window? Do not repeat the alert.
        last = self.last_alert.get(ip)
        if last is not None and now - last < self.window:
            return None
        self.last_alert[ip] = now

        return Alert(
            timestamp=now,
            rule=self.name,
            severity="high",
            risk_score=min(100, 60 + 3 * len(recent)),
            source_ip=ip,
            description=(
                f"{len(recent)} failed logins within {int(self.window.total_seconds())}s "
                f"(last username tried: '{event.get('username')}')"
            ),
        )


# ---------------------------------------------------------------
# Rule 2: Possible account compromise
# ---------------------------------------------------------------
class AccountCompromiseRule:
    """
    A successful login right after a streak of failed attempts from the same IP.
    This may mean the attacker has guessed the password.

    Only CONSECUTIVE failures count: any successful login resets the streak.
    This avoids false positives for normal users who mistype their password now and then.
    Default: a success after 5 or more consecutive failures within 5 minutes.
    """

    name = "account_compromise"

    def __init__(self, min_failures: int = 5, window_seconds: int = 300):
        self.min_failures = min_failures
        self.window = timedelta(seconds=window_seconds)
        # source_ip -> timestamps of the current streak of failed logins
        self.failures: dict[str, deque] = defaultdict(deque)

    def process(self, event: dict) -> Alert | None:
        event_type = event.get("event_type")
        ip = event["source_ip"]
        now = event["timestamp"]
        recent = self.failures[ip]

        # Forget failures older than the window
        while recent and now - recent[0] > self.window:
            recent.popleft()

        if event_type == "login_failed":
            recent.append(now)
            return None

        if event_type == "login_success":
            streak = len(recent)
            recent.clear()  # any successful login resets the failure streak
            if streak >= self.min_failures:
                return Alert(
                    timestamp=now,
                    rule=self.name,
                    severity="critical",
                    risk_score=95,
                    source_ip=ip,
                    description=(
                        f"Successful login as '{event.get('username')}' "
                        f"after {streak} consecutive failed attempts"
                    ),
                )

        return None
# ---------------------------------------------------------------
# The engine: sends every event to every rule
# ---------------------------------------------------------------
class DetectionEngine:
    def __init__(self, rules: list | None = None):
        self.rules = rules if rules is not None else [
            BruteForceRule(),
            AccountCompromiseRule(),
        ]

    def process(self, raw_event: dict) -> list[Alert]:
        """Analyze one event and return the alerts it triggered (usually none)."""
        # Ignore events that do not have the fields we need
        if "timestamp" not in raw_event or "source_ip" not in raw_event:
            return []

        # Convert the ISO text timestamp into a real datetime (without changing the original)
        event = {**raw_event, "timestamp": datetime.fromisoformat(raw_event["timestamp"])}

        alerts = []
        for rule in self.rules:
            alert = rule.process(event)
            if alert is not None:
                alerts.append(alert)
        return alerts