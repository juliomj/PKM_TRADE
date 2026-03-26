from pkm_trade.scheduler.jobs import start_scheduler
from pkm_trade.services.monitor import MonitorService


if __name__ == "__main__":
    MonitorService().run_once()
    # start_scheduler()  # habilite para execução contínua local
