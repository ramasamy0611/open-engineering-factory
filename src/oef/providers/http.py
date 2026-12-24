"""HTTP client for provider API calls."""

from __future__ import annotations

from typing import Any

import requests


class HttpClient:
    """Thin wrapper over requests for provider API calls."""

    def __init__(self, timeout: float = 60.0) -> None:
        self._session = requests.Session()
        self.timeout = timeout

    def request(
        self,
        method: str,
        url: str,
        *,
        headers: dict[str, str] | None = None,
        json: dict[str, Any] | None = None,
        params: dict[str, str] | None = None,
    ) -> tuple[int, dict[str, Any]]:
        """Send an HTTP request and return (status_code, parsed_body)."""
        response = self._session.request(
            method,
            url,
            headers=headers,
            json=json,
            params=params,
            timeout=self.timeout,
        )
        try:
            body: dict[str, Any] = response.json()
        except ValueError:
            body = {}
        return response.status_code, body

    def close(self) -> None:
        """Close the underlying session."""
        self._session.close()
