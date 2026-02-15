"""Tests for the Open-Meteo /v1/forecast endpoint.

Test strategy
=============
Each test follows a layered assertion pattern:

1. **Status code** – verifies the HTTP response code.
2. **Schema** – parses the body through a Pydantic model so any structural
   deviation causes a clear ``ValidationError``.
3. **Content rules** – domain-specific checks (coordinate proximity, array
   consistency, plausible numeric ranges).

Negative tests verify the error contract returned by the API for invalid
inputs.
"""

from __future__ import annotations

import allure
import pytest

from api.client import OpenMeteoClient
from api.models import ErrorResponse, ForecastResponse
from api.utils.allure_attachments import attach_exchange
from api.utils.assertions import (
    assert_array_lengths_match,
    assert_coordinate_proximity,
    assert_status,
    assert_temperature_range,
    parse_model,
)

# ---------------------------------------------------------------------------
# Coordinates used across multiple tests
# ---------------------------------------------------------------------------
BERLIN_LAT, BERLIN_LON = 52.52, 13.41
TOKYO_LAT, TOKYO_LON = 35.6762, 139.6503


@allure.feature("Forecast")
@allure.story("Current weather")
@allure.title("Current weather – status, schema, content")
class TestCurrentWeather:
    """Verify the ``current_weather`` object for known locations."""

    @pytest.mark.parametrize(
        "lat, lon, city",
        [
            (BERLIN_LAT, BERLIN_LON, "Berlin"),
            (TOKYO_LAT, TOKYO_LON, "Tokyo"),
        ],
        ids=["Berlin", "Tokyo"],
    )
    def test_current_weather(
        self, client: OpenMeteoClient, lat: float, lon: float, city: str
    ) -> None:
        with allure.step(f"Send request for current weather in {city}"):
            response = client.get_forecast(
                latitude=lat,
                longitude=lon,
                current_weather=True,
            )
        attach_exchange(response)

        # Layer 1 – status
        assert_status(response.status_code, 200)

        # Layer 2 – schema
        forecast = parse_model(ForecastResponse, response.json())

        # Layer 3 – content rules
        assert_coordinate_proximity(forecast.latitude, lat, "latitude")
        assert_coordinate_proximity(forecast.longitude, lon, "longitude")

        with allure.step("Assert current_weather section is present"):
            assert forecast.current_weather is not None, "current_weather missing"

        with allure.step("Assert temperature within plausible range"):
            temp = forecast.current_weather.temperature
            assert -50 <= temp <= 55, f"Temperature {temp} outside plausible range"

        with allure.step("Assert windspeed is non-negative"):
            assert forecast.current_weather.windspeed >= 0


@allure.feature("Forecast")
@allure.story("Hourly forecast")
@allure.title("Hourly temperature arrays – consistent lengths and sane values")
class TestHourlyForecast:
    """Verify hourly arrays are consistent and within physical bounds."""

    @pytest.mark.parametrize(
        "lat, lon, city, tz",
        [
            (BERLIN_LAT, BERLIN_LON, "Berlin", "Europe/Berlin"),
            (TOKYO_LAT, TOKYO_LON, "Tokyo", "Asia/Tokyo"),
        ],
        ids=["Berlin", "Tokyo"],
    )
    def test_hourly_temperature(
        self, client: OpenMeteoClient, lat: float, lon: float, city: str, tz: str
    ) -> None:
        with allure.step(f"Send request for hourly temperature in {city}"):
            response = client.get_forecast(
                latitude=lat,
                longitude=lon,
                hourly=["temperature_2m"],
                timezone=tz,
            )
        attach_exchange(response)

        assert_status(response.status_code, 200)
        forecast = parse_model(ForecastResponse, response.json())

        assert_coordinate_proximity(forecast.latitude, lat, "latitude")
        assert_coordinate_proximity(forecast.longitude, lon, "longitude")

        with allure.step("Assert hourly section is present"):
            assert forecast.hourly is not None, "hourly section missing"

        assert_array_lengths_match(
            {
                "hourly.time": forecast.hourly.time,
                "hourly.temperature_2m": forecast.hourly.temperature_2m,
            }
        )
        assert_temperature_range(forecast.hourly.temperature_2m, "hourly.temperature_2m")


@allure.feature("Forecast")
@allure.story("Daily forecast")
@allure.title("Daily min/max temperatures – arrays match and min ≤ max")
class TestDailyForecast:
    """Verify daily min/max arrays are consistent and logically ordered."""

    @pytest.mark.parametrize(
        "lat, lon, city",
        [
            (BERLIN_LAT, BERLIN_LON, "Berlin"),
            (TOKYO_LAT, TOKYO_LON, "Tokyo"),
        ],
        ids=["Berlin", "Tokyo"],
    )
    def test_daily_min_max(
        self, client: OpenMeteoClient, lat: float, lon: float, city: str
    ) -> None:
        with allure.step(f"Send request for daily forecast in {city}"):
            response = client.get_forecast(
                latitude=lat,
                longitude=lon,
                daily=["temperature_2m_max", "temperature_2m_min"],
                timezone="auto",
            )
        attach_exchange(response)

        assert_status(response.status_code, 200)
        forecast = parse_model(ForecastResponse, response.json())

        assert_coordinate_proximity(forecast.latitude, lat, "latitude")
        assert_coordinate_proximity(forecast.longitude, lon, "longitude")

        with allure.step("Assert daily section is present"):
            assert forecast.daily is not None, "daily section missing"

        assert_array_lengths_match(
            {
                "daily.time": forecast.daily.time,
                "daily.temperature_2m_max": forecast.daily.temperature_2m_max,
                "daily.temperature_2m_min": forecast.daily.temperature_2m_min,
            }
        )

        assert_temperature_range(forecast.daily.temperature_2m_max, "daily.temperature_2m_max")
        assert_temperature_range(forecast.daily.temperature_2m_min, "daily.temperature_2m_min")

        with allure.step("Assert daily min ≤ max for every day"):
            for i, (mn, mx) in enumerate(
                zip(
                    forecast.daily.temperature_2m_min,
                    forecast.daily.temperature_2m_max,
                )
            ):
                assert mn <= mx, f"Day {i}: min {mn} > max {mx}"


# ---------------------------------------------------------------------------
# Negative tests
# ---------------------------------------------------------------------------


@allure.feature("Forecast")
@allure.story("Negative scenarios")
@allure.title("Invalid latitude/longitude returns error")
@pytest.mark.negative
class TestInvalidCoordinates:
    """API should reject coordinates outside the valid range."""

    @pytest.mark.parametrize(
        "lat, lon, description",
        [
            (999, 13.41, "latitude out of range (+999)"),
            (52.52, 999, "longitude out of range (+999)"),
            (-999, -999, "both coordinates wildly out of range"),
        ],
        ids=["bad-lat", "bad-lon", "bad-both"],
    )
    def test_invalid_coordinates(
        self, client: OpenMeteoClient, lat: float, lon: float, description: str
    ) -> None:
        with allure.step(f"Send request with {description}"):
            response = client.get_forecast(
                latitude=lat,
                longitude=lon,
                current_weather=True,
            )
        attach_exchange(response)

        assert_status(response.status_code, 400)
        error = parse_model(ErrorResponse, response.json())

        with allure.step("Assert error flag is True"):
            assert error.error is True

        with allure.step("Assert reason is non-empty"):
            assert len(error.reason) > 0, "Expected a non-empty error reason"


@allure.feature("Forecast")
@allure.story("Negative scenarios")
@allure.title("Non-numeric / malformed parameter values return error")
@pytest.mark.negative
class TestMalformedParams:
    """API should return an error when parameter values are not parseable."""

    @pytest.mark.parametrize(
        "extra, description",
        [
            ({"latitude": "not_a_number", "longitude": "13.41"}, "non-numeric latitude"),
            (
                {"latitude": "52.52", "longitude": "13.41", "hourly": "no_such_variable"},
                "invalid hourly variable name",
            ),
        ],
        ids=["non-numeric-lat", "bad-hourly-variable"],
    )
    def test_malformed_params(
        self, client: OpenMeteoClient, extra: dict, description: str
    ) -> None:
        with allure.step(f"Send request with {description}"):
            response = client.get_forecast(extra_params=extra)
        attach_exchange(response)

        assert_status(response.status_code, 400)
        error = parse_model(ErrorResponse, response.json())

        with allure.step("Assert error flag is True"):
            assert error.error is True

        with allure.step("Assert reason is non-empty"):
            assert len(error.reason) > 0, "Expected a non-empty error reason"
