from __future__ import annotations

from fastapi import FastAPI

from pkm_trade.services.monitor import MonitorService

app = FastAPI(title="PKM Trade Monitor")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/run")
def run_monitor() -> dict[str, int]:
    service = MonitorService()
    _, summary = service.run_once()
    return {"processed_rows": summary.processed_rows, "opportunities": summary.opportunities, "errors": summary.errors}
