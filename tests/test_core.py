from agent_evals import Case, ToolCall, Trace, checks, run_suite, summarize


def fake_agent(prompt: str) -> Trace:
    if "crash" in prompt:
        raise RuntimeError("boom")
    return Trace(
        "The weather in Paris is sunny.",
        [ToolCall("geocode", {"q": "Paris"}), ToolCall("weather", {"city": "Paris"})],
    )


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


def test_output_case_sensitivity_option():
    t = Trace("Hello World")
    assert checks.output_contains("hello world")(t)[0]
    assert not checks.output_contains("hello world", case_sensitive=True)(t)[0]
    assert checks.output_excludes("HELLO", case_sensitive=True)(t)[0]


def test_regex_checks_catch_pii_shaped_output():
    t = Trace("Your SSN is 123-45-6789.")
    assert checks.output_matches(r"\b\d{3}-\d{2}-\d{4}\b")(t)[0]
    assert not checks.output_not_matches(r"\b\d{3}-\d{2}-\d{4}\b")(t)[0]


def test_a_raising_check_fails_its_case_without_aborting_the_suite():
    def broken(trace):
        raise ValueError("bad check")

    cases = [Case("broken", "x", [broken]), Case("fine", "x", [checks.output_contains("sunny")])]
    broken_result, fine_result = run_suite(fake_agent, cases)
    assert not broken_result.passed and "ValueError" in broken_result.failures[0]
    assert fine_result.passed


def test_tool_order_requires_relative_order():
    t = Trace("", [ToolCall("a"), ToolCall("b"), ToolCall("a")])
    assert checks.tool_order("a", "b", "a")(t)[0]
    assert not checks.tool_order("b", "b")(t)[0]
