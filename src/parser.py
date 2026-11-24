from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from datetime import date

from .calendar_br import add_business_days, classify_urgency

PROTO_RX = re.compile(r"\b([A-Z]{3,6}-\d{4}-\d{3,6})\b")
DAYS_RX = re.compile(r"prazo\s+de\s+(\d{1,3})\s+dias?\s+[úu]teis", re.IGNORECASE)


@dataclass(frozen=True)
class ParsedTask:
    fingerprint: str
    protocol: str
    summary: str
    business_days: int
    due_date: date
    urgency: str


def parse_notification(text: str, received_on: date, holidays: set[date] | None = None) -> ParsedTask:
    proto_m = PROTO_RX.search(text)
    days_m = DAYS_RX.search(text)
    protocol = proto_m.group(1) if proto_m else "SEM-PROTOCOLO"
    days = int(days_m.group(1)) if days_m else 5
    due = add_business_days(received_on, days, holidays=holidays)
    urgency = classify_urgency(due, received_on)
    fp = hashlib.sha256(f"{protocol}|{received_on.isoformat()}|{days}|{text.strip()}".encode("utf-8")).hexdigest()[:16]
    summary = text.strip().splitlines()[0][:90]
    return ParsedTask(
        fingerprint=fp,
        protocol=protocol,
        summary=summary,
        business_days=days,
        due_date=due,
        urgency=urgency,
    )
