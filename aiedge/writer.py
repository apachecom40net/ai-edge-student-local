"""
aiedge.writer -- the LOG WRITER. This is what we give you.

We own the contract: the shape of a log record, and how it lands on disk.
You own the MEASUREMENT: capturing what actually happened on a call.

    LogWriter  (ours)   -- validates a record and appends it to log.jsonl
    measure()  (yours)  -- times the call, pulls the token counts, computes cost

Why the split? Because "measure the thing" is the entire point of this course, and
you cannot learn it by calling someone else's function. You will write a wrapper
that times an API call and reads its token usage. It is about fifteen lines. Those
fifteen lines are the reflex that every later MAKE depends on.

What we will NOT let you do is invent your own log format -- because then nobody
could compare your results to anyone else's.

Usage:

    from aiedge import LogWriter

    log = LogWriter(assignment="a1")     # opens ./log.jsonl

    # ... you make the call, you time it, you read the usage ...

    log.write(
        model=MODEL,
        input_tokens=resp.usage.input_tokens,
        output_tokens=resp.usage.output_tokens,
        latency_s=elapsed,
        params={"temperature": temp},
        correctness="unk",
        extra={"temperature": temp, "sys_id": sys_id, ...},
        output_preview=text,
    )

    log.summary()
"""

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional

from pydantic import ValidationError

from .schema import PRICES, Correctness, LogEntry


def price_of(model: str, input_tokens: int, output_tokens: int) -> float:
    """USD cost of one call. Uses the price table in schema.py.

    You will call this from your measure(). It is the one piece of arithmetic
    we hand you, because getting the decimal point wrong on a price table is
    not a learning experience -- it is just a wrong number in your chart.
    """
    if model not in PRICES:
        raise KeyError(
            f"No price on file for {model!r}. Known models: {sorted(PRICES)}. "
            "Add it to PRICES in aiedge/schema.py and say so in your FINDINGS."
        )
    in_rate, out_rate = PRICES[model]
    return (input_tokens / 1_000_000) * in_rate + (output_tokens / 1_000_000) * out_rate


class LogWriter:
    """Append-only, validated, git-diffable log of LLM calls.

    Append-only on purpose: you cannot quietly rewrite history to make a chart
    look better. The log is evidence.
    """

    def __init__(self, assignment: str, path: "str | Path" = "log.jsonl"):
        self.assignment = assignment
        self.path = Path(path)
        self.path.touch(exist_ok=True)
        self._n = 0
    def write(
        self,
        *,
        model: str,
        input_tokens: int,
        output_tokens: int,
        latency_s: float,
        correctness: Correctness,
        params: Optional[Dict[str, Any]] = None,
        extra: Optional[Dict[str, Any]] = None,
        output_preview: Optional[str] = None,
        error: Optional[str] = None,
        cost_usd: Optional[float] = None,
    ) -> LogEntry:
        """Validate one record and append it. Raises if the record is malformed.

        It raises ON PURPOSE. A log line that does not conform is worse than no
        log line, because you will not notice it until you are making the chart.
        """
        if cost_usd is None:
            cost_usd = price_of(model, input_tokens, output_tokens)

        try:
            entry = LogEntry(
                run_id=str(uuid.uuid4())[:8],
                assignment=self.assignment,
                ts=datetime.now(timezone.utc).isoformat(),
                model=model,
                params=params or {},
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                latency_s=latency_s,
                cost_usd=cost_usd,
                correctness=correctness,
                extra=extra or {},
                output_preview=(output_preview or "")[:200] or None,
                error=error,
            )
        except ValidationError as e:
            raise ValueError(
                "LogWriter REFUSED this record -- it does not match the contract.\n"
                "This is the writer doing its job. Read the complaint below.\n\n"
                f"{e}"
            ) from e

        with self.path.open("a") as f:
            f.write(entry.model_dump_json() + "\n")
        self._n += 1
        return entry

    def summary(self) -> Dict[str, Any]:
        """Totals for everything THIS assignment has written to the log file."""
        rows = self.read(assignment=self.assignment, path=self.path)
        if not rows:
            print("log is empty -- did any calls actually run?")
            return {}

        total_cost = sum(r["cost_usd"] for r in rows)
        total_in = sum(r["input_tokens"] for r in rows)
        total_out = sum(r["output_tokens"] for r in rows)
        mean_lat = sum(r["latency_s"] for r in rows) / len(rows)

        print(f"\n--- {self.assignment} summary ---")
        print(f"  calls            {len(rows)}")
        print(f"  input tokens     {total_in:,}")
        print(f"  output tokens    {total_out:,}")
        print(f"  mean latency     {mean_lat:.2f}s")
        print(f"  TOTAL COST       ${total_cost:.4f}")
        print(f"  log              {self.path}\n")

        return {
            "calls": len(rows),
            "input_tokens": total_in,
            "output_tokens": total_out,
            "mean_latency_s": mean_lat,
            "total_cost_usd": total_cost,
        }

    @staticmethod
    def read(assignment: Optional[str] = None,
             path: "str | Path" = "log.jsonl") -> list:
        """Read log.jsonl back into a list of dicts. Used by visualize.py."""
        p = Path(path)
        if not p.exists():
            return []
        rows = []
        for line in p.read_text().splitlines():
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            if assignment is None or row.get("assignment") == assignment:
                rows.append(row)
        return rows
