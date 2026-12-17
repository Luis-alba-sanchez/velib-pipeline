import json
from pathlib import Path

import pytest
import requests

FIXTURES_DIR = Path(__file__).parent / "fixtures"


def _load_fixture(filename: str) -> dict:
    with open(FIXTURES_DIR / filename, encoding="utf-8") as f:
        return json.load(f)


@pytest.fixture
def station_status_payload() -> dict:
    return _load_fixture("station_status_sample.json")


@pytest.fixture
def station_information_payload() -> dict:
    return _load_fixture("station_information_sample.json")


class FakeResponse:
    """Imite requests.Response : juste ce dont fetch_feed a besoin."""

    def __init__(self, payload: dict, status_code: int = 200):
        self._payload = payload
        self.status_code = status_code

    def json(self) -> dict:
        return self._payload

    def raise_for_status(self) -> None:
        if self.status_code >= 400:
            raise requests.HTTPError(f"HTTP {self.status_code}")


class FakeSession:
    """Imite requests.Session, sans réseau, et enregistre les appels reçus."""

    def __init__(self, response: FakeResponse):
        self.response = response
        self.calls = []

    def get(self, url, timeout=None):
        self.calls.append((url, timeout))
        return self.response


@pytest.fixture
def fake_session():
    """Fabrique de fausses sessions : fake_session(payload, status_code=200)."""

    def _make(payload: dict, status_code: int = 200) -> FakeSession:
        return FakeSession(FakeResponse(payload, status_code))

    return _make
