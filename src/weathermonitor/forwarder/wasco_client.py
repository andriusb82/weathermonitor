from __future__ import annotations

import logging
from typing import Any

import httpx

logger = logging.getLogger(__name__)


class WascoClient:
    """
    HTTP client for the Wasco Central System REST API.

    TODO: update endpoint paths and payload structure when full spec arrives.
    """

    def __init__(self, base_url: str, api_key: str, timeout: float = 10.0) -> None:
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout
        self._headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}

    def send_reading(self, payload: dict[str, Any]) -> None:
        # TODO: confirm endpoint path from Wasco spec
        url = f"{self._base_url}/readings"

        response = httpx.post(url, json=payload, headers=self._headers, timeout=self._timeout)
        response.raise_for_status()

        logger.debug("Reading accepted by Wasco", extra={"device_id": payload.get("device_id")})
