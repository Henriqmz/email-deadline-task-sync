from __future__ import annotations

import json
from datetime import date
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Any

from .calendar_br import DEFAULT_BR_HOLIDAYS_2026 as DEFAULT_BR_HOLIDAYS
from .parser import parse_notification

STUDIO_HTML = """<!doctype html>
<html lang="pt-BR" data-theme="dark">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Email Deadline &amp; Business Days Sync Studio</title>
  <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600&family=Plus+Jakarta+Sans:wght@400;600;700;800&display=swap" rel="stylesheet" />
  <style>
    :root, [data-theme="dark"] {
      --bg: #050a0f; --surface: #0b1219; --surface-2: #111b24; --surface-hover: #172430;
      --text: #f0f7fc; --muted: #9ab3c8; --accent: #d4f1ff; --accent-ink: #050a0f;
      --accent-soft: rgba(212, 241, 255, 0.11); --accent-border: rgba(212, 241, 255, 0.34);
      --border: rgba(212, 241, 255, 0.14);
      --ok-bg: rgba(52, 211, 153, 0.15); --ok-text: #6ee7b7;
      --warn-bg: rgba(251, 191, 36, 0.15); --warn-text: #fcd34d;
      --err-bg: rgba(248, 113, 113, 0.15); --err-text: #fca5a5;
    }
    [data-theme="light"] {
      --bg: #f0f7fc; --surface: #ffffff; --surface-2: #e3eef6; --surface-hover: #d5e5f1;
      --text: #050a0f; --muted: #395064; --accent: #050a0f; --accent-ink: #f0f7fc;
      --accent-soft: rgba(5, 10, 15, 0.08); --accent-border: rgba(5, 10, 15, 0.3);
      --border: rgba(5, 10, 15, 0.14);
      --ok-bg: #ecfdf5; --ok-text: #047857;
      --warn-bg: #fffbeb; --warn-text: #b45309;
      --err-bg: #fef2f2; --err-text: #b91c1c;
    }
    * { box-sizing: border-box; }
    body { margin: 0; font-family: "Plus Jakarta Sans", system-ui, sans-serif; background: var(--bg); color: var(--text); min-height: 100vh; }
    .shell-header {
      padding: 18px max(24px, calc((100% - 1180px) / 2)); border-bottom: 1px solid var(--border);
      background: var(--surface); display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 1rem;
    }
    .brand { display: flex; align-items: center; gap: 0.85rem; }
    .logo { width: 38px; height: 38px; border-radius: 10px; background: var(--accent); color: var(--accent-ink); display: grid; place-items: center; font-weight: 900; font-size: 0.84rem; }
    .brand-title { font-weight: 800; font-size: 1.08rem; }
    .brand-sub { font-size: 0.78rem; color: var(--muted); }
    .btn {
      display: inline-flex; align-items: center; justify-content: center; gap: 0.4rem;
      padding: 0.54rem 0.96rem; border-radius: 9px; border: 1px solid var(--border);
      background: var(--surface-2); color: var(--text); font: inherit; font-size: 0.82rem; font-weight: 700; cursor: pointer;
    }
    .btn:hover { background: var(--surface-hover); border-color: var(--accent-border); }
    .btn-primary { background: var(--accent); color: var(--accent-ink); border-color: var(--accent); }
    .shell-body { width: min(1180px, calc(100% - 48px)); margin: 0 auto; padding: 26px 0 44px; }
    .kpi-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 0.9rem; margin-bottom: 22px; }
    .kpi { background: var(--surface-2); border: 1px solid var(--border); border-left: 4px solid var(--accent); border-radius: 12px; padding: 0.95rem 1.1rem; }
    .kpi-label { font-size: 0.72rem; color: var(--muted); font-weight: 700; text-transform: uppercase; letter-spacing: 0.06em; }
    .kpi-val { font-size: 1.65rem; font-weight: 800; color: var(--accent); margin-top: 0.2rem; }
    .grid { display: grid; grid-template-columns: 0.92fr 1.28fr; gap: 20px; align-items: start; }
    .card { background: var(--surface-2); border: 1px solid var(--border); border-radius: 14px; padding: 1.25rem; }
    .card h2 { margin: 0 0 0.35rem; font-size: 1.04rem; }
    .sub { margin: 0 0 1rem; font-size: 0.82rem; color: var(--muted); }
    .input, textarea { width: 100%; padding: 0.62rem 0.85rem; border-radius: 9px; border: 1px solid var(--border); background: var(--bg); color: var(--text); font: inherit; font-size: 0.85rem; margin-bottom: 0.8rem; }
    textarea { min-height: 115px; resize: vertical; }
    label { display: block; font-size: 0.78rem; font-weight: 600; color: var(--muted); margin-bottom: 0.25rem; }
    table { width: 100%; border-collapse: collapse; font-size: 0.83rem; }
    th, td { text-align: left; padding: 0.72rem 0.55rem; border-bottom: 1px solid var(--border); }
    th { font-size: 0.7rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.06em; }
    .mono { font-family: "JetBrains Mono", monospace; font-size: 0.75rem; color: var(--muted); }
    .badge { display: inline-block; font-family: "JetBrains Mono", monospace; font-size: 0.69rem; font-weight: 700; padding: 0.2rem 0.55rem; border-radius: 999px; }
    .u-CRITICA, .u-CRITICAL, .u-HIGH, .u-ALTA { background: var(--err-bg); color: var(--err-text); }
    .u-MEDIUM, .u-MEDIA { background: var(--warn-bg); color: var(--warn-text); }
    .u-NORMAL, .u-LOW { background: var(--ok-bg); color: var(--ok-text); }
    .toast { position: fixed; right: 24px; bottom: 24px; padding: 0.72rem 1.1rem; border-radius: 10px; background: var(--accent); color: var(--accent-ink); font-weight: 700; font-size: 0.83rem; opacity: 0; pointer-events: none; transition: opacity 0.2s; }
    .toast.show { opacity: 1; }
    @media (max-width: 920px) { .kpi-grid { grid-template-columns: repeat(2, 1fr); } .grid { grid-template-columns: 1fr; } }
  </style>
</head>
<body>
  <header class="shell-header">
    <div class="brand">
      <span class="logo">SLA</span>
      <div>
        <div class="brand-title">Email Deadline &amp; Business Days Sync</div>
        <div class="brand-sub">Parser Regex · Dias Úteis + Feriados Nacionais · Deduplicação SHA-256</div>
      </div>
    </div>
    <button id="themeToggle" type="button" class="btn" style="border-radius:999px">
      <span id="themeIcon">☀</span> <span id="themeLabel">Modo Claro</span>
    </button>
  </header>

  <main class="shell-body">
    <section class="kpi-grid">
      <div class="kpi"><div class="kpi-label">Tarefas Ativas</div><div class="kpi-val" id="kTotal">--</div></div>
      <div class="kpi"><div class="kpi-label">Urgência Alta/Crítica</div><div class="kpi-val" id="kUrgent">--</div></div>
      <div class="kpi"><div class="kpi-label">Duplicatas Ignoradas</div><div class="kpi-val" id="kDup">--</div></div>
      <div class="kpi"><div class="kpi-label">Feriados no Calendário</div><div class="kpi-val" id="kHol">--</div></div>
    </section>

    <div class="grid">
      <section class="card">
        <h2>Parser de Notificação &amp; Calculadora SLA</h2>
        <p class="sub">Informe uma data-base (ex.: <code>2026-11-18</code>, antes do feriado de 20/11) para validar o salto de feriados e fins de semana.</p>
        <form id="parseForm">
          <label>Data de Recebimento do E-mail</label>
          <input id="fDate" type="date" class="input" value="2026-11-18" required />
          <label>Corpo da Notificação / Intimação Corporativa</label>
          <textarea id="fText" required>Protocolo FIN-2026-4410: Enviar comprovantes de auditoria fiscal no prazo de 3 dias úteis.</textarea>
          <button type="submit" class="btn btn-primary" style="width:100%">Extrair Prazo &amp; Sincronizar Tarefa</button>
        </form>
      </section>

      <section class="card">
        <h2>Fila Idempotente de Prazos Calculados</h2>
        <p class="sub">Reenviar a mesma notificação não duplica tarefas graças ao fingerprint determinístico SHA-256.</p>
        <div style="overflow-x:auto">
          <table>
            <thead><tr><th>Urgência / Protocolo</th><th>Resumo</th><th>Prazo Útil</th><th>Vencimento Fatal</th></tr></thead>
            <tbody id="tasksBody"></tbody>
          </table>
        </div>
      </section>
    </div>
  </main>

  <div id="toast" class="toast"></div>

  <script>
    const root = document.documentElement;
    function applyTheme(t) {
      root.setAttribute("data-theme", t);
      localStorage.setItem("sla-theme", t);
      document.getElementById("themeIcon").textContent = t === "light" ? "☾" : "☀";
      document.getElementById("themeLabel").textContent = t === "light" ? "Modo Escuro" : "Modo Claro";
    }
    applyTheme(localStorage.getItem("sla-theme") || "dark");
    document.getElementById("themeToggle").addEventListener("click", () => {
      applyTheme(root.getAttribute("data-theme") === "dark" ? "light" : "dark");
    });

    function toast(m) {
      const el = document.getElementById("toast");
      el.textContent = m; el.classList.add("show");
      setTimeout(() => el.classList.remove("show"), 2600);
    }

    async function loadState() {
      const s = await (await fetch("/api/tasks")).json();
      document.getElementById("kTotal").textContent = s.tasks.length;
      document.getElementById("kUrgent").textContent = s.tasks.filter(t => ["CRITICAL", "CRÍTICA", "CRITICA", "HIGH", "ALTA"].includes(t.urgency.toUpperCase())).length;
      document.getElementById("kDup").textContent = s.duplicates_blocked;
      document.getElementById("kHol").textContent = s.holidays_count;

      const tbody = document.getElementById("tasksBody");
      tbody.innerHTML = "";
      s.tasks.forEach(t => {
        const uKey = t.urgency.normalize("NFD").replace(/[\\u0300-\\u036f]/g, "").toUpperCase();
        const tr = document.createElement("tr");
        tr.innerHTML = `
          <td><span class="badge u-${uKey}">${t.urgency}</span><br/><strong style="display:inline-block;margin-top:4px">${t.protocol}</strong></td>
          <td>${t.summary}<br/><span class="mono">sha256: ${t.fingerprint}</span></td>
          <td class="mono"><strong>${t.business_days}d úteis</strong><br/>rec: ${t.received_on}</td>
          <td><strong style="color:var(--accent);font-family:'JetBrains Mono',monospace">${t.due_date}</strong></td>
        `;
        tbody.appendChild(tr);
      });
    }

    document.getElementById("parseForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      const res = await (await fetch("/api/tasks", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          received_on: document.getElementById("fDate").value,
          text: document.getElementById("fText").value,
        }),
      })).json();
      toast(res.message);
      loadState();
    });

    loadState();
  </script>
</body>
</html>
"""


def run_studio(port: int = 8024, host: str = "127.0.0.1") -> None:
    seen: set[str] = set()
    tasks: list[dict[str, Any]] = []
    stats = {"duplicates_blocked": 0}

    def ingest(raw_text: str, rec: date) -> bool:
        t = parse_notification(raw_text, received_on=rec)
        if t.fingerprint in seen:
            stats["duplicates_blocked"] += 1
            return False
        seen.add(t.fingerprint)
        tasks.insert(
            0,
            {
                "fingerprint": t.fingerprint,
                "protocol": t.protocol,
                "summary": t.summary,
                "business_days": t.business_days,
                "received_on": rec.strftime("%d/%m/%Y"),
                "due_date": t.due_date.strftime("%d/%m/%Y"),
                "urgency": t.urgency,
            },
        )
        return True

    base = date(2026, 11, 18)
    ingest("Protocolo OPS-2026-8891: Responder auditoria crítica de SLA no prazo de 2 dias úteis.", base)
    ingest("Protocolo INV-2026-1042: Regularizar documentação fiscal no prazo de 5 dias úteis.", base)
    ingest("Protocolo SUP-2026-3300: Enviar relatório mensal de conformidade no prazo de 10 dias úteis.", base)

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, fmt: str, *args) -> None:
            pass

        def _json(self, obj: Any) -> None:
            raw = json.dumps(obj, ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def do_GET(self) -> None:
            if self.path == "/api/tasks":
                self._json(
                    {
                        "tasks": tasks,
                        "duplicates_blocked": stats["duplicates_blocked"],
                        "holidays_count": len(DEFAULT_BR_HOLIDAYS),
                    }
                )
                return
            raw = STUDIO_HTML.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def do_POST(self) -> None:
            if self.path == "/api/tasks":
                length = int(self.headers.get("Content-Length", "0"))
                body = json.loads(self.rfile.read(length).decode("utf-8"))
                rec = date.fromisoformat(body["received_on"])
                added = ingest(body["text"], rec)
                msg = (
                    f"Prazo calculado: vence em {tasks[0]['due_date']}!"
                    if added
                    else "Notificação idêntica bloqueada por hash SHA-256!"
                )
                self._json({"added": added, "message": msg})
                return
            self.send_error(404)

    httpd = HTTPServer((host, port), Handler)
    print(f"Email Deadline Sync Studio em http://{host}:{port}")
    httpd.serve_forever()
