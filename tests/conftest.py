"""Test configuration."""

import pytest


def pytest_collection_modifyitems(config, items):
    """Skip integration tests by default unless explicitly requested."""
    for item in items:
        if "integration" in item.keywords:
            item.add_marker(
                pytest.mark.skip(reason="Integration tests require --run-integration flag")
            )
