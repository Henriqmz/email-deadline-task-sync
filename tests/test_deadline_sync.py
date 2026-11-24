from datetime import date

from src.calendar_br import add_business_days
from src.parser import parse_notification


def test_add_business_days_skips_weekend_and_holiday():
    # 2026-11-18 (Wed) + 3 business days skips 20/11 (holiday) and 21-22/11 (weekend) -> 24/11 (Tue)
    due = add_business_days(date(2026, 11, 18), 3)
    assert due == date(2026, 11, 24)


def test_parse_notification_extracts_protocol_and_urgency():
    task = parse_notification(
        "Protocolo OPS-2026-8891: Responder auditoria no prazo de 2 dias úteis.",
        received_on=date(2026, 11, 16),  # Mon -> Wed 18/11 (delta 2 -> CRITICA)
    )
    assert task.protocol == "OPS-2026-8891"
    assert task.business_days == 2
    assert task.due_date == date(2026, 11, 18)
    assert task.urgency == "CRITICA"
