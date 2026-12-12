"""API client for the Kommt Kevin Online? predictions endpoint."""

from dataclasses import dataclass
from datetime import datetime
from typing import Any

import aiohttp

from .const import API_BASE_URL, API_PREDICTION_PATH, API_TWITCH_STATUS_PATH

REQUEST_TIMEOUT = aiohttp.ClientTimeout(total=30)


@dataclass(frozen=True)
class Prediction:
    """A single prediction entry returned by the API."""

    event_type: str
    date: datetime
    day: str


@dataclass(frozen=True)
class Predictions:
    """Prediction for today and for the next live stream."""

    today: Prediction | None
    next_live: Prediction | None
    has_streamed_today: bool


def _parse_prediction(data: dict[str, Any]) -> Prediction:
    return Prediction(
        event_type=data["eventType"],
        date=datetime.fromisoformat(data["date"]),
        day=data["day"],
    )


def _parse_twitch_status(data: dict[str, Any]) -> bool:
    return data["type"] == "live"


class PapaplatteApi:
    """Thin client for the public predictions endpoint."""

    def __init__(self, session: aiohttp.ClientSession) -> None:
        """Initialize."""
        self._session = session

    async def async_get_predictions(self) -> Predictions:
        """Fetch the predictions for today and the next live stream."""
        async with self._session.get(
            API_BASE_URL + API_PREDICTION_PATH, timeout=REQUEST_TIMEOUT
        ) as response:
            response.raise_for_status()
            data: dict[str, Any] = await response.json()
        return Predictions(
            today=(
                _parse_prediction(data["prediction"])
                if data["prediction"] is not None
                else None
            ),
            next_live=(
                _parse_prediction(data["nextLivePrediction"])
                if data["nextLivePrediction"] is not None
                else None
            ),
            has_streamed_today=data["hasStreamedToday"],
        )

    async def async_get_stream_is_live(self) -> bool:
        """Fetch the current status of the twitch stream. Either online or offline."""
        async with self._session.get(
            API_BASE_URL + API_TWITCH_STATUS_PATH, timeout=REQUEST_TIMEOUT
        ) as response:
            response.raise_for_status()
            data: dict[str, Any] = await response.json()
        return _parse_twitch_status(data)
