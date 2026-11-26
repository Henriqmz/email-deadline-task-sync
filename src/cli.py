from __future__ import annotations

import argparse
from datetime import date

from .parser import parse_notification
from .server import run_studio


def main() -> None:
    parser = argparse.ArgumentParser(description="Email Deadline & Business Days Task Sync")
    parser.add_argument("--demo", action="store_true", help="Processa notificações sintéticas de demonstração")
    parser.add_argument("--serve", action="store_true", help="Inicia o estúdio web de cálculo de prazos")
    parser.add_argument("--port", type=int, default=8024, help="Porta do estúdio web (padrão: 8024)")
    args = parser.parse_args()
    if args.serve:
        run_studio(port=args.port)
        return
    if not args.demo:
        print("Use --demo para testar no terminal ou --serve para abrir o painel web.")
        return

    samples = [
        "Protocolo INV-2026-1042: Regularizar documentação fiscal no prazo de 5 dias úteis.",
        "Protocolo OPS-2026-8891: Responder auditoria de SLA no prazo de 2 dias úteis.",
        "Protocolo SUP-2026-3300: Enviar relatório mensal de conformidade no prazo de 10 dias úteis.",
    ]
    base_date = date(2026, 11, 18)  # inclui feriado 20/11 na contagem
    for msg in samples:
        task = parse_notification(msg, received_on=base_date)
        print(
            f"[{task.urgency}] {task.protocol} | Prazo: {task.business_days}d úteis -> "
            f"Vence {task.due_date.strftime('%d/%m/%Y')} | hash={task.fingerprint}"
        )


if __name__ == "__main__":
    main()
