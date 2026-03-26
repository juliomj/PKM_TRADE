from __future__ import annotations

from datetime import datetime

import gspread
from google.oauth2.service_account import Credentials

from pkm_trade.config.settings import settings
from pkm_trade.models.enums import CardCondition
from pkm_trade.models.schemas import ComparisonResult, MonitoredCard, RunSummary
from pkm_trade.parsers.normalization import normalize_condition, normalize_language


class GoogleSheetsService:
    SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]

    def __init__(self) -> None:
        credentials = Credentials.from_service_account_file(settings.google_credentials_path, scopes=self.SCOPES)
        self.gc = gspread.authorize(credentials)
        self.spreadsheet = self.gc.open_by_key(settings.google_sheet_id)

    def _monitor_sheet(self):
        return self.spreadsheet.worksheet(settings.google_monitor_sheet)

    def read_monitored_cards(self) -> list[MonitoredCard]:
        ws = self._monitor_sheet()
        rows = ws.get_all_values()
        monitored: list[MonitoredCard] = []
        for i, row in enumerate(rows[1:], start=2):
            if len(row) < 4 or row[3].strip().upper() != "SIM":
                continue

            condition = normalize_condition(row[2])
            language = normalize_language(row[1])
            if condition is None:
                condition = CardCondition.NM
            monitored.append(
                MonitoredCard(
                    row_number=i,
                    name=row[0].strip(),
                    language=language or row[1].strip(),
                    condition=condition,
                    enabled=True,
                )
            )
        return monitored

    def write_results(self, results: list[ComparisonResult]) -> None:
        ws = self._monitor_sheet()
        for result in results:
            if not result.row_number:
                continue
            ws.update(
                f"E{result.row_number}:N{result.row_number}",
                [[
                    str(result.liga_price or ""),
                    str(result.myp_price or ""),
                    str(result.difference_brl or ""),
                    str(result.difference_pct or ""),
                    result.opportunity.value,
                    result.best_source.value,
                    result.status.value,
                    str(result.liga_url or ""),
                    str(result.myp_url or ""),
                    result.updated_at.isoformat(),
                ]],
            )

    def append_history(self, results: list[ComparisonResult]) -> None:
        ws = self.spreadsheet.worksheet(settings.google_history_sheet)
        for result in results:
            ws.append_row(
                [
                    datetime.utcnow().isoformat(),
                    result.name,
                    result.language,
                    result.condition.value,
                    str(result.liga_price or ""),
                    str(result.myp_price or ""),
                    str(result.difference_brl or ""),
                    str(result.difference_pct or ""),
                    result.opportunity.value,
                    result.status.value,
                    str(result.liga_url or ""),
                    str(result.myp_url or ""),
                ]
            )

    def append_run_summary(self, summary: RunSummary) -> None:
        ws = self.spreadsheet.worksheet(settings.google_logs_sheet)
        ws.append_row(
            [
                summary.run_id,
                summary.started_at.isoformat(),
                summary.finished_at.isoformat(),
                summary.total_rows,
                summary.processed_rows,
                summary.opportunities,
                summary.errors,
            ]
        )
