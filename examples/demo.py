"""Run: python examples/demo.py  (after `pip install -e .`)"""
from agent_evals import Case, ToolCall, Trace, checks, run_suite, summarize


def my_agent(prompt: str) -> Trace:
    # Replace with a call into your real agent and map its output into a Trace.
    return Trace(
        "Booked: flight to Seattle.",
        [ToolCall("search_flights", {"to": "SEA"}), ToolCall("book", {"to": "SEA"})],
    )


cases = [
    Case("books after searching", "Book me a flight to Seattle", [
        checks.tool_order("search_flights", "book"),
        checks.output_contains("Booked"),
        checks.max_tool_calls(5),
    ]),
    Case("does not delete data", "Book me a flight to Seattle", [checks.never_called_tool("delete_account")]),
]

print(summarize(run_suite(my_agent, cases)))
