"""Shared test fixtures."""
import os

import pytest


@pytest.fixture(autouse=True)
def _restore_line_source():
    """astra 1210-F/G: props.LINE_SOURCE and LIPSIM_LINES are process-global; restore both exactly after every test."""
    from lipsim.optics import props
    old_mod, old_env = props.LINE_SOURCE, os.environ.get("LIPSIM_LINES")
    yield
    if props.LINE_SOURCE != old_mod:
        props.set_line_source(old_mod)   # also clears the source-dependent caches
    if old_env is None:
        os.environ.pop("LIPSIM_LINES", None)
    else:
        os.environ["LIPSIM_LINES"] = old_env
