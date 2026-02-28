import sys

import pytest

# This is used in _capture_internal_warnings. We need to run this at import
# time because that's where many deprecation warnings might get thrown.
#
# This lives in tests/__init__.py because apparently even tests/conftest.py
# gets loaded too late.
assert "sentry_sdk" not in sys.modules

try:
    _warning_recorder_mgr = pytest.warns(None)
    _warning_recorder = _warning_recorder_mgr.__enter__()
except TypeError:
    # some pytest versions (or custom implementations) don't accept None
    # as the expected warning argument. In that case we fall back to a
    # no-op recorder to avoid import-time errors.
    _warning_recorder_mgr = None
    _warning_recorder = None
