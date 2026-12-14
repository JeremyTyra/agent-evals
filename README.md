# agent-evals

A tiny, dependency-free harness for testing **tool-using agents** by what they *do*, not just what they say.

Most agent bugs are behavioral: wrong tool, wrong order, too many calls, a forbidden action. `agent-evals` records a `Trace` (final output + ordered tool calls) and lets you assert on it.

## Install

```bash
pip install -e .
```

## Usage

```python
from agent_evals import Case, ToolCall, Trace, checks, run_suite, summarize

def my_agent(prompt: str) -> Trace:
    ...  # call your agent (any framework) and map the result into a Trace

cases = [
    Case("books after searching", "Book me a flight to Seattle", [
        checks.tool_order("search_flights", "book"),
        checks.never_called_tool("delete_account"),
        checks.max_tool_calls(5),
    ]),
]
print(summarize(run_suite(my_agent, cases)))
```

## Built-in checks

| Check | Asserts |
|---|---|
| `output_contains` / `output_excludes` | Final answer text (case-insensitive; pass `case_sensitive=True` to change) |
| `output_matches` / `output_not_matches` | Regex on the final answer (e.g. PII-shaped strings) |
| `called_tool(name, **args)` | A tool was called with matching args |
| `never_called_tool(name)` | Safety guardrail: a tool was not used |
| `tool_order(*names)` | Tools appear in relative order |
| `max_tool_calls(n)` | Tool-call budget |

A check is just `Trace -> (bool, message)`, so custom checks are one-liners.

## Design

- **Framework-agnostic**: an agent is any `Callable[[str], Trace]`.
- **Crash-safe**: agent exceptions and exceptions raised inside a check become failed cases, never aborted runs.
- **Zero dependencies**: stdlib only.

## Develop

```bash
pip install -e . pytest
pytest
```

## License

MIT
