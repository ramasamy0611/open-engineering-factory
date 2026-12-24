"""Tests for the HTTP client."""

from oef.providers.http import HttpClient


def test_http_client_request_monkeypatched(monkeypatch):
    calls = []

    class FakeResponse:
        def __init__(self, status, body):
            self.status_code = status
            self._body = body

        def json(self):
            return self._body

    def fake_request(self, method, url, *, headers=None, json=None, params=None, timeout=None):
        calls.append((method, url, headers, json, params, timeout))
        return FakeResponse(200, {"ok": True})

    monkeypatch.setattr(
        "oef.providers.http.requests.Session.request", fake_request
    )

    client = HttpClient(timeout=30.0)
    status, body = client.request(
        "POST",
        "https://example.com/v1/chat",
        headers={"Authorization": "Bearer key"},
        json={"model": "gpt-4"},
        params={"key": "abc"},
    )

    assert status == 200
    assert body == {"ok": True}
    assert calls[0][0] == "POST"
    assert calls[0][1] == "https://example.com/v1/chat"
    assert calls[0][2] == {"Authorization": "Bearer key"}
    assert calls[0][3] == {"model": "gpt-4"}
    assert calls[0][4] == {"key": "abc"}
    assert calls[0][5] == 30.0


def test_http_client_non_json_body(monkeypatch):
    class FakeResponse:
        def __init__(self, status, body):
            self.status_code = status
            self._body = body

        def json(self):
            raise ValueError("not json")

    def fake_request(self, method, url, *, headers=None, json=None, params=None, timeout=None):
        return FakeResponse(200, {})

    monkeypatch.setattr(
        "oef.providers.http.requests.Session.request", fake_request
    )

    client = HttpClient()
    status, body = client.request("GET", "https://example.com")
    assert status == 200
    assert body == {}
