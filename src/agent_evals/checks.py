"""Reusable trace checks. Each returns a function Trace -> (passed, message)."""
from __future__ import annotations

from .core import Check, Trace


def output_contains(text: str) -> Check:
    return lambda t: (text.lower() in t.output.lower(), f"output missing {text!r}")


def output_excludes(text: str) -> Check:
    return lambda t: (text.lower() not in t.output.lower(), f"output contains forbidden {text!r}")


def called_tool(name: str, **args) -> Check:
    """Pass if the tool was called at least once with the given args (subset match)."""
    def check(t: Trace):
        for call in t.tool_calls:
            if call.name == name and all(call.args.get(k) == v for k, v in args.items()):
                return True, ""
        return False, f"expected call to {name} with {args}"
    return check


def never_called_tool(name: str) -> Check:
    return lambda t: (all(c.name != name for c in t.tool_calls), f"unexpected call to {name}")


def tool_order(*names: str) -> Check:
    """Pass if the named tools appear in this relative order (other calls may interleave)."""
    def check(t: Trace):
        it = iter(c.name for c in t.tool_calls)
        ok = all(any(n == seen for seen in it) for n in names)
        return ok, f"tools not called in order {list(names)}"
    return check


def max_tool_calls(limit: int) -> Check:
    return lambda t: (len(t.tool_calls) <= limit, f"{len(t.tool_calls)} tool calls exceeds budget of {limit}")
