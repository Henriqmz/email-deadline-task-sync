# Email Deadline & Business Days Task Sync

Automação em Python para leitura de notificações estruturadas (e-mails/alertas de sistemas externos), extração de códigos de protocolo e prazos, **cálculo exato de vencimentos em dias úteis (excluindo finais de semana e feriados nacionais/regionais)** e criação idempotente de tarefas em gerenciadores como TickTick, Todoist ou CRM.

## Recursos

- **Calculadora de Dias Úteis:** suporta calendário configurável de feriados nacionais e estaduais, regra de início no próximo dia útil e priorização automática por urgência (`CRÍTICA`, `ALTA`, `NORMAL`).
- **Parser Flexível:** extrai código de protocolo (`PROTO-YYYY-NNNN`), tipo de pendência e prazo em dias úteis a partir de textos livres de notificações.
- **Deduplicação via Hash:** evita criar tarefas repetidas quando a mesma notificação é reprocessada.

## Como Executar

```bash
python -m src.cli --demo
pytest -v
```
