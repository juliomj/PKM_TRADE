from __future__ import annotations

from apscheduler.schedulers.blocking import BlockingScheduler

from pkm_trade.config.settings import settings
from pkm_trade.logging_utils.logger import get_logger
from pkm_trade.services.monitor import MonitorService


def start_scheduler() -> None:
    logger = get_logger("scheduler")
    service = MonitorService()
    scheduler = BlockingScheduler(timezone="UTC")

    for hour in [item.strip() for item in settings.run_hours_utc.split(",") if item.strip()]:
        scheduler.add_job(service.run_once, "cron", hour=int(hour), minute=0, id=f"run-{hour}", replace_existing=True)

    logger.info("scheduler_started", hours=settings.run_hours_utc)
    scheduler.start()
