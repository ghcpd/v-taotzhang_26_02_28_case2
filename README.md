# Trace Propagation Fix

## What changed

✅ Updated `sentry_sdk.tracing_utils.should_propagate_trace` so that **trace headers are never added to requests sent to the SDK’s own monitoring/ingestion endpoint** (the DSN’s host/port). This prevents the SDK from tracing its own internal telemetry calls.

This fixes the issue where `sentry-trace` headers were being attached to every outgoing request, including those to the monitoring server.

## Why

Requests sent to the Sentry monitoring endpoint should not be treated as external application traffic. Propagating trace headers into the SDK’s own transport can create noisy traces and could cause problems with recursive tracing.

## How it works

- We detect the monitoring endpoint by comparing the outgoing request’s host+port to the DSN’s host+port.
- If they match, `should_propagate_trace` returns `False`, regardless of `trace_propagation_targets`.

## How to verify

Run the provided test script:

```bash
python test_trace_propagation.py
```

Or run the unit tests that cover the tracing behavior:

```bash
python -m pytest basecode/tests/tracing/test_misc.py -q
```
