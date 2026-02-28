"""
Test script for trace propagation behavior.

This test verifies that trace headers are not propagated to certain endpoints
while still being propagated to regular external services.
"""
import sys
import os

# Add basecode to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'basecode'))

import sentry_sdk
from sentry_sdk import Hub
from sentry_sdk.tracing_utils import should_propagate_trace
from sentry_sdk.utils import Dsn


def test_trace_propagation_to_monitoring_endpoint():
    """
    Test that trace headers are NOT propagated to the SDK's own monitoring endpoint.
    
    When the SDK sends data to its configured monitoring server, it should not
    include trace headers in those requests. This prevents circular tracing
    and ensures clean separation between the application's traces and the SDK's
    internal communication.
    """
    # Initialize with a sample DSN pointing to a monitoring server
    dsn = "https://abc123@mymonitoring.example.com/12345"
    sentry_sdk.init(
        dsn=dsn,
        traces_sample_rate=1.0,
    )
    
    # Ensure the transport has the parsed DSN
    Hub.current.client.transport.parsed_dsn = Dsn(dsn)
    
    # The monitoring server URL - should NOT receive trace headers
    monitoring_url = "https://mymonitoring.example.com/api/12345/store/"
    
    # Verify that trace propagation is disabled for the monitoring endpoint
    result = should_propagate_trace(Hub.current, monitoring_url)
    assert result == False, (
        f"Trace propagation should be disabled for monitoring endpoint. "
        f"URL: {monitoring_url}, but got: {result}"
    )
    
    print("PASS: Trace headers correctly not propagated to monitoring endpoint")


def test_trace_propagation_to_external_services():
    """
    Test that trace headers ARE propagated to regular external services.
    
    For normal HTTP requests to external services, trace headers should still
    be propagated as expected for distributed tracing purposes.
    """
    dsn = "https://abc123@mymonitoring.example.com/12345"
    sentry_sdk.init(
        dsn=dsn,
        traces_sample_rate=1.0,
    )
    
    Hub.current.client.transport.parsed_dsn = Dsn(dsn)
    
    # Regular external service URLs - should receive trace headers
    external_urls = [
        "https://api.example.com/users",
        "https://service.internal.com/data",
        "http://localhost:8080/endpoint",
    ]
    
    for url in external_urls:
        result = should_propagate_trace(Hub.current, url)
        assert result == True, (
            f"Trace propagation should be enabled for external service. "
            f"URL: {url}, but got: {result}"
        )
    
    print("PASS: Trace headers correctly propagated to external services")


def test_various_monitoring_url_formats():
    """
    Test various URL formats that point to the monitoring endpoint.
    
    Regardless of URL variations (http/https, with/without port, etc.),
    requests to the monitoring server should not include trace headers.
    """
    test_cases = [
        # (DSN, URL to test, expected_result)
        (
            "https://key@monitor.ingest.example.io/12312012",
            "http://example.com/api",
            True,  # External service - should propagate
        ),
        (
            "https://key@monitor.ingest.example.io/12312012",
            "https://monitor.ingest.example.io/api/12312012/store/",
            False,  # Monitoring endpoint - should NOT propagate
        ),
        (
            "https://key@monitor.ingest.example.io/12312012",
            "http://monitor.ingest.example.io/12312012",
            False,  # Monitoring endpoint (different scheme) - should NOT propagate
        ),
        (
            "https://key@localmonitor.company.com/12345",
            "http://localmonitor.company.com/api/store",
            False,  # Local monitoring server - should NOT propagate
        ),
        (
            "https://key@monitor.ingest.example.io/12312012",
            "http://other.ingest.example.io/12312012",
            True,  # Different subdomain - should propagate
        ),
    ]
    
    for dsn, url, expected in test_cases:
        sentry_sdk.init(
            dsn=dsn,
            traces_sample_rate=1.0,
        )
        Hub.current.client.transport.parsed_dsn = Dsn(dsn)
        
        result = should_propagate_trace(Hub.current, url)
        assert result == expected, (
            f"Trace propagation mismatch.\n"
            f"  DSN: {dsn}\n"
            f"  URL: {url}\n"
            f"  Expected: {expected}\n"
            f"  Got: {result}"
        )
    
    print("PASS: Various monitoring URL formats handled correctly")


def main():
    """Run all tests."""
    print("=" * 60)
    print("Running trace propagation tests...")
    print("=" * 60)
    
    try:
        test_trace_propagation_to_monitoring_endpoint()
        test_trace_propagation_to_external_services()
        test_various_monitoring_url_formats()
        
        print("=" * 60)
        print("All tests PASSED!")
        print("=" * 60)
        return 0
        
    except AssertionError as e:
        print("=" * 60)
        print(f"TEST FAILED: {e}")
        print("=" * 60)
        return 1
    except Exception as e:
        print("=" * 60)
        print(f"ERROR: {e}")
        print("=" * 60)
        return 1


if __name__ == "__main__":
    sys.exit(main())
