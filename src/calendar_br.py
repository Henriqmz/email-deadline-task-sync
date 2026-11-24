from __future__ import annotations

from datetime import date, timedelta

DEFAULT_BR_HOLIDAYS_2026: set[date] = {
    date(2026, 1, 1),   # Confraternização Universal
    date(2026, 4, 3),   # Sexta-feira Santa
    date(2026, 4, 21),  # Tiradentes
    date(2026, 5, 1),   # Dia do Trabalho
    date(2026, 9, 7),   # Independência
    date(2026, 10, 12), # Nossa Senhora Aparecida
    date(2026, 11, 2),  # Finados
    date(2026, 11, 15), # Proclamação da República
    date(2026, 11, 20), # Consciência Negra
    date(2026, 12, 25), # Natal
}


def is_business_day(d: date, holidays: set[date] | None = None) -> bool:
    cal = holidays if holidays is not None else DEFAULT_BR_HOLIDAYS_2026
    return d.weekday() < 5 and d not in cal


def add_business_days(start: date, business_days: int, holidays: set[date] | None = None) -> date:
    """Adds N business days to start, skipping weekends and configured holidays."""
    if business_days < 0:
        raise ValueError("business_days deve ser >= 0")
    cur = start
    remaining = business_days
    while remaining > 0:
        cur += timedelta(days=1)
        if is_business_day(cur, holidays):
            remaining -= 1
    return cur


def classify_urgency(due_date: date, today: date) -> str:
    delta = (due_date - today).days
    if delta <= 2:
        return "CRITICA"
    if delta <= 5:
        return "ALTA"
    return "NORMAL"
