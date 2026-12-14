"""Framework-agnostic evaluation harness for tool-using agents."""
from __future__ import annotations

import time
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field


@dataclass
class ToolCall:
    name: str
    args: dict = field(default_factory=dict)


@dataclass
class Trace:
    """What an agent did: its final answer plus the ordered tool calls."""
    output: str
    tool_calls: list[ToolCall] = field(default_factory=list)


# A check inspects a trace and returns (passed, message).
Check = Callable[[Trace], tuple[bool, str]]


@dataclass
class Case:
    name: str
    prompt: str
    checks: list[Check]


@dataclass
class Result:
    case: str
    passed: bool
    failures: list[str]
    seconds: float
    error: str | None = None


def run_suite(agent: Callable[[str], Trace], cases: Iterable[Case]) -> list[Result]:
    """Run each case against `agent`. Agent exceptions are recorded, not raised."""
    results = []
    for case in cases:
        start = time.perf_counter()
        try:
            trace = agent(case.prompt)
        except Exception as exc:  # noqa: BLE001 - an agent crash is a failed case
            results.append(Result(case.name, False, [], time.perf_counter() - start, repr(exc)))
            continue
        failures = []
        for check in case.checks:
            try:
                ok, msg = check(trace)
            except Exception as exc:  # a broken check fails its case instead of aborting the suite
                ok, msg = False, f"check raised {type(exc).__name__}: {exc}"
            if not ok:
                failures.append(msg)
        results.append(Result(case.name, not failures, failures, time.perf_counter() - start))
    return results


def summarize(results: list[Result]) -> str:
    passed = sum(r.passed for r in results)
    lines = [f"{passed}/{len(results)} passed"]
    for r in results:
        status = "PASS" if r.passed else "FAIL"
        lines.append(f"  [{status}] {r.case} ({r.seconds:.3f}s)")
        if r.error:
            lines.append(f"         error: {r.error}")
        for f in r.failures:
            lines.append(f"         - {f}")
    return "\n".join(lines)
