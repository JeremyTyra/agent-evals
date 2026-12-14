from agent_evals import Case, ToolCall, Trace, checks, run_suite, summarize


def fake_agent(prompt: str) -> Trace:
    if "crash" in prompt:
        raise RuntimeError("boom")
    return Trace("The weather in Paris is sunny.", [ToolCall("geocode", {"q": "Paris"}), ToolCall("weather", {"city": "Paris"})])


def test_passing_case():
    case = Case("ok", "weather in Paris", [
        checks.output_contains("sunny"),
        checks.called_tool("weather", city="Paris"),
        checks.tool_order("geocode", "weather"),
        checks.max_tool_calls(3),
    ])
    (r,) = run_suite(fake_agent, [case])
    assert r.passed and not r.failures


def test_failing_checks_are_reported():
    case = Case("bad", "weather in Paris", [
        checks.never_called_tool("weather"),
        checks.tool_order("weather", "geocode"),
        checks.called_tool("weather", city="Rome"),
    ])
    (r,) = run_suite(fake_agent, [case])
    assert not r.passed and len(r.failures) == 3


def test_agent_exception_is_a_failed_case():
    (r,) = run_suite(fake_agent, [Case("crash", "crash now", [])])
    assert not r.passed and "boom" in r.error


def test_summarize():
    results = run_suite(fake_agent, [Case("ok", "hi", [checks.output_contains("Paris")])])
    assert summarize(results).startswith("1/1 passed")
