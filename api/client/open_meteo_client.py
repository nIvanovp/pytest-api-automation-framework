"""Thin HTTP client wrapper around the Open-Meteo forecast API."""

from __future__ import annotations

from typing import Any

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from api.config.settings import Settings, get_settings


class OpenMeteoClient:

    FORECAST_PATH = "/v1/forecast"

    def __init__(self, settings: Settings | None = None) -> None:
        self._settings = settings or get_settings()
        self._session = self._build_session()

    def get_forecast(
        self,
        *,
        latitude: float | None = None,
        longitude: float | None = None,
        current_weather: bool = False,
        hourly: list[str] | None = None,
        daily: list[str] | None = None,
        timezone: str | None = None,
        extra_params: dict[str, Any] | None = None,
    ) -> requests.Response:
        params: dict[str, Any] = {}

        if latitude is not None:
            params["latitude"] = latitude
        if longitude is not None:
            params["longitude"] = longitude
        if current_weather:
            params["current_weather"] = "true"
        if hourly:
            params["hourly"] = ",".join(hourly)
        if daily:
            params["daily"] = ",".join(daily)
        if timezone:
            params["timezone"] = timezone
        if extra_params:
            params.update(extra_params)

        url = f"{self._settings.BASE_URL}{self.FORECAST_PATH}"
        return self._session.get(url, params=params, timeout=self._settings.TIMEOUT_SECONDS)

    def close(self) -> None:
        self._session.close()

    def _build_session(self) -> requests.Session:
        session = requests.Session()
        retry = Retry(
            total=self._settings.RETRY_COUNT,
            backoff_factor=0.3,
            status_forcelist=[502, 503, 504],
            allowed_methods=["GET"],
        )
        adapter = HTTPAdapter(max_retries=retry)
        session.mount("https://", adapter)
        session.mount("http://", adapter)
        return session
