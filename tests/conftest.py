"""Shared fixtures for the Open-Meteo test suite."""

from __future__ import annotations

import pytest

from api.client import OpenMeteoClient


@pytest.fixture(scope="session")
def client() -> OpenMeteoClient:
    c = OpenMeteoClient()
    yield c
    c.close()
