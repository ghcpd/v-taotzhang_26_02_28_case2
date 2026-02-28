# Trace Propagation Fix

This repository contains a patch to the Sentry Python SDK addressing an issue
with HTTP tracing headers being attached to requests that the SDK makes to its
own monitoring endpoint.

## What Changed

- **`sentry_sdk/tracing_utils.py`**
  - Enhanced `should_propagate_trace`:
    - The function now inspects the client's DSN (from transport or options) and
      automatically disables propagation for any URL whose hostname matches the
      DSN host.  Scheme and port differences are ignored to handle mixed
      HTTP/HTTPS configurations.
    - Added explanatory documentation and robust URL parsing with error
      handling.
  - Imported `urlsplit` to support URL parsing in a Python 2/3 compatible way.

- **Tests**
  - Added new unit tests in `basecode/tests/tracing/test_misc.py` verifying that
    propagation is suppressed for the SDK's own monitoring server under a
    variety of URL formats, while still allowing external URLs.
  - Included necessary imports (`Dsn`) and added comments describing the new
    test cases.
  - Touched `tests/__init__.py` and `tests/conftest.py` to make the test suite
    runnable in the current environment by guarding against `pytest.warns(None)`
    issues. These changes are purely for local validation and do not affect the
    SDK functionality.

## Why

Without this change the SDK would append `sentry-trace` (and related baggage)
headers to every outbound HTTP request, including those used to deliver event
and transaction data to Sentry itself. This produced confusing internal traces
and could create cycles when the monitoring endpoint also sampled the trace.

The provided `test_trace_propagation.py` script demonstrates the problem and
succeeds after these fixes. The new unit tests ensure regression coverage.

## Running Tests

To verify the fix locally:

```bash
python test_trace_propagation.py
pytest basecode/tests/tracing/test_misc.py::test_should_propagate_trace \
    basecode/tests/tracing/test_misc.py::test_should_not_propagate_to_own_monitoring_endpoint
```

All tests should pass, confirming that trace headers are only propagated to
external services.

---

The remaining codebase and existing tests are untouched aside from the
additions above.