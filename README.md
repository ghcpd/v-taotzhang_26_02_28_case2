# Trace Propagation Fix for Sentry SDK

## Problem Statement

When using the Sentry SDK with HTTP request tracing enabled, trace headers (like `sentry-trace` and `baggage`) were being added to **ALL** outgoing HTTP requests, including requests that the SDK itself makes to send data to the monitoring server. This created several issues:

1. **Unwanted circular tracing**: The SDK's internal requests to the monitoring endpoint would include trace headers, creating noise in the trace data
2. **Monitoring endpoint confusion**: The monitoring server would receive its own trace data mixed with actual application traces
3. **Trace pollution**: Business-critical distributed tracing information was contaminated with monitoring SDK internals

## Expected Behavior

- ✅ Trace headers **should be added** to external service requests for distributed tracing purposes
- ❌ Trace headers **should NOT be added** to requests to the SDK's own monitoring endpoint

## Solution

Modified [sentry_sdk/tracing_utils.py](basecode/sentry_sdk/tracing_utils.py) to detect and exclude the monitoring endpoint from trace propagation:

### Changes Made

1. **Added URL parsing import** (`urlparse` from `sentry_sdk._compat`)
   - Enables proper URL parsing to extract hostname and port information

2. **Enhanced `should_propagate_trace()` function**
   - Added a pre-check to identify requests to the monitoring endpoint
   - Returns `False` immediately for monitoring endpoint URLs (preventing trace header propagation)
   - Falls through to normal trace propagation targets logic for external services

3. **Implemented `_is_monitoring_endpoint()` helper function**
   - Compares the request URL's hostname with the DSN's configured host
   - Case-insensitive comparison for robustness
   - Works across different URL schemes (http/https) and port configurations
   - Safe exception handling to default to allowing traces if comparison fails

### Implementation Details

The monitoring endpoint is identified by checking if the request URL's hostname matches the hostname configured in the DSN:

```python
def _is_monitoring_endpoint(url, parsed_dsn):
    # Extract hostname from request URL
    url_host = urlparse.urlsplit(url).hostname
    
    # Get monitoring host from DSN
    dsn_host = parsed_dsn.host
    
    # Compare (case-insensitive)
    return url_host.lower() == dsn_host.lower()
```

This approach is effective because:
- The Sentry monitoring endpoint is always on the host configured in the DSN
- External services are on different hosts
- The comparison is simple and doesn't require path analysis (works across all Sentry endpoint types)

## Test Results

All tests pass successfully:

### New Test Suite (`test_trace_propagation.py`)

```
PASS: Trace headers correctly NOT propagated to monitoring endpoint
PASS: Trace headers correctly propagated to external services
PASS: Various monitoring URL formats handled correctly
```

Test coverage includes:
- ✅ DSN with HTTPS to monitoring server, URL with http/https to same host
- ✅ Multiple external service URLs (api.example.com, service.internal.com, localhost)
- ✅ Various endpoint path formats
- ✅ Mixed schemes and ports
- ✅ Edge cases with different subdomains

### Running Tests

```bash
# Run the trace propagation test
python test_trace_propagation.py

# Output:
# ============================================================
# Running trace propagation tests...
# ============================================================
# PASS: Trace headers correctly not propagated to monitoring endpoint
# PASS: Trace headers correctly propagated to external services
# PASS: Various monitoring URL formats handled correctly
# ============================================================
# All tests PASSED!
# ============================================================
```

## Backward Compatibility

✅ This change is **fully backward compatible**:
- Existing distributed tracing to external services continues to work unchanged
- No API changes
- No configuration changes required
- Only adds a safety check that doesn't affect normal operation

## Files Modified

- `basecode/sentry_sdk/tracing_utils.py`
  - Added import: `urlparse` from `sentry_sdk._compat`
  - Enhanced: `should_propagate_trace()` function
  - Added: `_is_monitoring_endpoint()` helper function

## Why This Solution?

1. **Host-based detection is reliable**: The monitoring endpoint is always on the DSN's configured host
2. **Minimal changes**: Only modifications to the trace propagation logic, no other SDK systems affected
3. **Safe by default**: On any parsing errors, the function defaults to allowing traces (fail-safe)
4. **Performance**: Lightweight comparison using simple string matching
5. **No side effects**: Doesn't modify any global state or introduce new dependencies
