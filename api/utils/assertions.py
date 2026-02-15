"""
The helpers follow a three-tier approach:
  1. **Status code** – fast-fail if the HTTP status is unexpected.
  2. **Schema** – parse the JSON body through a Pydantic model; a
     ``ValidationError`` gives a clear diff on schema drift.
  3. **Content rules** – domain-specific checks (coordinate tolerance,
     array consistency, plausible numeric ranges).
"""

from __future__ import annotations

from typing import TypeVar

import allure
from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)


def assert_status(actual: int, expected: int = 200) -> None:
    """Assert the HTTP status code matches the expectation."""
    with allure.step(f"Assert status code == {expected}"):
        assert actual == expected, f"Expected status {expected}, got {actual}"


def parse_model(model_cls: type[T], data: dict) -> T:
    """Parse *data* through *model_cls*; raises ``ValidationError`` on drift."""
    with allure.step(f"Parse response with {model_cls.__name__}"):
        return model_cls.model_validate(data)


def assert_coordinate_proximity(
    actual: float,
    expected: float,
    label: str,
    tolerance: float = 0.1,
) -> None:
    """Assert that a returned coordinate is within *tolerance* of the request."""
    with allure.step(f"Assert {label} ≈ {expected} (±{tolerance})"):
        diff = abs(actual - expected)
        assert diff <= tolerance, (
            f"{label}: expected ≈{expected}, got {actual} (diff={diff:.4f})"
        )


def assert_array_lengths_match(arrays: dict[str, list], expected_len: int | None = None) -> None:
    """Assert that all arrays share the same length.
    """
    with allure.step("Assert array lengths are consistent"):
        lengths = {name: len(arr) for name, arr in arrays.items()}
        if expected_len is None:
            expected_len = next(iter(lengths.values()))
        for name, length in lengths.items():
            assert length == expected_len, (
                f"Array '{name}' has length {length}, expected {expected_len}. "
                f"All lengths: {lengths}"
            )


def assert_temperature_range(
    values: list[float],
    label: str,
    low: float = -90.0,
    high: float = 60.0,
) -> None:
    """Assert all temperatures fall within a plausible physical range.
    """
    with allure.step(f"Assert {label} temperatures in [{low}, {high}]"):
        for i, v in enumerate(values):
            assert low <= v <= high, (
                f"{label}[{i}] = {v} is outside [{low}, {high}]"
            )
