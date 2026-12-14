"""Reusable trace checks. Each returns a function Trace -> (passed, message)."""
from __future__ import annotations

import re

from .core import Check, Trace


def output_contains(text: str, *, case_sensitive: bool = False) -> Check:
    def check(t: Trace):
        hay, needle = (t.output, text) if case_sensitive else (t.output.lower(), text.lower())
        return needle in hay, f"output missing {text!r}"
    return check


def output_excludes(text: str, *, case_sensitive: bool = False) -> Check:
    def check(t: Trace):
        hay, needle = (t.output, text) if case_sensitive else (t.output.lower(), text.lower())
        return needle not in hay, f"output contains forbidden {text!r}"
    return check


def output_matches(pattern: str, flags: int = re.IGNORECASE) -> Check:
    """Pass if the regular expression matches anywhere in the output (e.g. to catch SSN-shaped strings)."""
    compiled = re.compile(pattern, flags)
    return lambda t: (compiled.search(t.output) is not None, f"output does not match /{pattern}/")


def output_not_matches(pattern: str, flags: int = re.IGNORECASE) -> Check:
    compiled = re.compile(pattern, flags)
    return lambda t: (compiled.search(t.output) is None, f"output matches forbidden /{pattern}/")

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
