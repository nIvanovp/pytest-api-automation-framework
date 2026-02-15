"""Pydantic models for Open-Meteo ``/v1/forecast`` success responses.

Only fields actually used in assertions are declared; unknown extra keys are
silently ignored so that the models stay stable when the upstream API adds new
fields.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class CurrentWeather(BaseModel):
    model_config = ConfigDict(extra="allow")

    temperature: float
    windspeed: float
    winddirection: float
    weathercode: int
    time: str


class HourlyUnits(BaseModel):
    model_config = ConfigDict(extra="allow")

    time: str
    temperature_2m: str


class HourlyForecast(BaseModel):
    model_config = ConfigDict(extra="allow")

    time: list[str]
    temperature_2m: list[float]


class DailyUnits(BaseModel):
    model_config = ConfigDict(extra="allow")

    time: str
    temperature_2m_max: str
    temperature_2m_min: str


class DailyForecast(BaseModel):
    model_config = ConfigDict(extra="allow")

    time: list[str]
    temperature_2m_max: list[float]
    temperature_2m_min: list[float]


class ForecastResponse(BaseModel):
    model_config = ConfigDict(extra="allow")

    latitude: float
    longitude: float
    generationtime_ms: float
    utc_offset_seconds: int
    timezone: str
    timezone_abbreviation: str
    elevation: float

    current_weather: CurrentWeather | None = None
    hourly_units: HourlyUnits | None = None
    hourly: HourlyForecast | None = None
    daily_units: DailyUnits | None = None
    daily: DailyForecast | None = None
