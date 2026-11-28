"""Append-only TSV decision trail logger for agrostack (modeled after pstack's /show-me-your-work).

Every agronomic decision, sensor fallback, or stage-gate intervention is logged as a single line
with columns:
  ts | phase | decision | why | evidence | result
Evidence must be a concrete pointer (script:line, sensor reading, commit, or check ID), never prose.
"""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

DECISION_LOG_HEADER = "ts\tphase\tdecision\twhy\tevidence\tresult\n"
FORBIDDEN_FORMULA_PREFIXES = ("=", "+", "-", "@")


def _sanitize_cell(value: str) -> str:
    """Strip tabs/newlines and escape spreadsheet-formula prefixes per pstack /show-me-your-work."""
    cleaned = " ".join(str(value).replace("\t", " ").replace("\r", " ").replace("\n", " ").split())
    if cleaned.startswith(FORBIDDEN_FORMULA_PREFIXES):
        cleaned = "'" + cleaned
    return cleaned


class AgroDecisionLogger:
    """Append-only TSV decision trail logger."""

    def __init__(self, log_path: str | Path = "decisions.tsv") -> None:
        self.log_path = Path(log_path)

    def append(
        self,
        phase: str,
        decision: str,
        why: str,
        evidence: str,
        result: str,
        timestamp_utc: datetime | None = None,
    ) -> dict[str, str]:
        """Append one immutable decision row to the TSV file, creating the header on first write."""
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.log_path.exists() or self.log_path.stat().st_size == 0:
            self.log_path.write_text(DECISION_LOG_HEADER, encoding="utf-8")

        ts_str = (timestamp_utc or datetime.now(timezone.utc)).strftime("%Y-%m-%dT%H:%M:%SZ")
        row = {
            "ts": ts_str,
            "phase": _sanitize_cell(phase),
            "decision": _sanitize_cell(decision),
            "why": _sanitize_cell(why),
            "evidence": _sanitize_cell(evidence),
            "result": _sanitize_cell(result),
        }
        line = f"{row['ts']}\t{row['phase']}\t{row['decision']}\t{row['why']}\t{row['evidence']}\t{row['result']}\n"
        with self.log_path.open("a", encoding="utf-8") as fh:
            fh.write(line)
        return row

    def read_rows(self) -> list[dict[str, str]]:
        """Read all logged decision rows from the TSV file."""
        if not self.log_path.exists():
            return []
        lines = self.log_path.read_text(encoding="utf-8").splitlines()
        if len(lines) <= 1:
            return []
        headers = lines[0].split("\t")
        rows: list[dict[str, str]] = []
        for line in lines[1:]:
            if not line.strip():
                continue
            parts = line.split("\t")
            rows.append(dict(zip(headers, parts)))
        return rows
