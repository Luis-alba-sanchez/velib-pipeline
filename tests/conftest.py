import json
from pathlib import Path

import pytest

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
