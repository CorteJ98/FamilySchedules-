"""Shared test settings: tests never call a real language model."""

import pytest


@pytest.fixture(autouse=True)
def no_real_model(monkeypatch):
    monkeypatch.setenv("PLAN_WRITER", "template")
