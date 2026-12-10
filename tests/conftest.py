"""Shared test fixtures."""
import pytest


@pytest.fixture(autouse=True)
def _restore_line_source():
    """astra 1210-F: props.LINE_SOURCE is process-global; restore it after every test so results do not depend on order."""
    from lipsim.optics import props
    old = props.LINE_SOURCE
    yield
    if props.LINE_SOURCE != old:
        props.set_line_source(old)
