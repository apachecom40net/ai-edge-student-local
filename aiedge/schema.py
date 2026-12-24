"""
aiedge.schema -- THE CONTRACT.

There is exactly one shape for a log record in this course, and this is it.

Why does this exist? Because in MAKE 6 you will compare your numbers to your
own numbers from MAKE 1, and in the feedback program someone will compare your
numbers to a hundred other students' numbers. None of that works if everyone
invents their own JSON.

So: we own the schema. You own the measurement.

The pedagogical double-duty: LogEntry.model_json_schema() emits a JSON Schema.
In MAKE 3, when you define your first tool, you will hand the model a JSON
Schema describing its input. You built the shape of a tool before you knew the
word for it.
"""

from typing import Any, Dict, Literal, Optional

from pydantic import BaseModel, Field

# "unk" = not yet judged. Legal ONLY through MAKE 1.
# From MAKE 2 on, you must decide: did this call actually do the job? pass / fail.
Correctness = Literal["unk", "pass", "fail"]


class LogEntry(BaseModel):
    """One LLM call. One line of log.jsonl."""

    # --- identity -----------------------------------------------------------
    run_id: str = Field(..., description="Unique id for this single call.")
    assignment: str = Field(..., description="Which MAKE produced this: a0..a7.")
    ts: str = Field(..., description="ISO-8601 UTC timestamp of the call.")

    # --- what you asked for -------------------------------------------------
    model: str = Field(..., description="Model string, e.g. claude-haiku-4-5-20251001.")
    params: Dict[str, Any] = Field(
        default_factory=dict,
        description="Call parameters you varied: temperature, max_tokens, etc.",
    )

    # --- what it cost -------------------------------------------------------
    input_tokens: int = Field(..., ge=0)
    output_tokens: int = Field(..., ge=0)
    latency_s: float = Field(..., ge=0.0, description="Wall-clock seconds for the call.")
    cost_usd: float = Field(..., ge=0.0, description="Computed from tokens and price table.")

    # --- was it any good? ---------------------------------------------------
    correctness: Correctness = Field(
        ...,
        description='"unk" only through MAKE 1. After that: "pass" or "fail".',
    )

    # --- the per-MAKE slot --------------------------------------------------
    extra: Dict[str, Any] = Field(
        default_factory=dict,
        description="MAKE-specific fields. See specs.py for what each MAKE requires.",
    )

    # --- for your own eyeballs ----------------------------------------------
    output_preview: Optional[str] = Field(
        None, description="First ~200 chars of the response. For debugging, not analysis."
    )
    error: Optional[str] = Field(None, description="If the call blew up, what it said.")


# Price table: USD per 1,000,000 tokens. (input, output)
# Update this when prices change -- and note in your FINDINGS if they did.
PRICES = {
    "claude-haiku-4-5-20251001": (1.00, 5.00),
    "claude-sonnet-4-6": (3.00, 15.00),
}
