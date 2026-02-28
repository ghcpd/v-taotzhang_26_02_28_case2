# Trace Propagation Fix

## What was changed

- Updated `sentry_sdk/tracing_utils.py` to prevent the SDK from adding trace headers to requests that are destined for the SDK's own monitoring endpoint.
- Added a helper (`_is_monitoring_endpoint`) that detects whether a given URL matches the configured DSN host/port.
- The `should_propagate_trace` function now returns `False` for monitoring endpoints before evaluating `trace_propagation_targets`.

## Why this change was needed

When tracing was enabled, the SDK was propagating trace headers (e.g., `sentry-trace`) to *all* outgoing HTTP requests, including those that the SDK itself makes to send events to the monitoring server. This creates noise and can cause circular tracing issues.

The new behavior ensures:

- ✅ External requests still get trace headers according to `trace_propagation_targets`.
- ✅ Requests to the SDK's own monitoring endpoint never receive trace headers.

## How to verify

Run the provided test script:

```bash
python test_trace_propagation.py
```
