import json
from pathlib import Path

import pytest

FIXTURES_DIR = Path(__file__).parent / "fixtures"


@pytest.fixture
def station_status_payload() -> dict:
    with open(FIXTURES_DIR / "station_status_sample.json", encoding="utf-8") as f:
        return json.load(f)


@pytest.fixture
def station_information_payload() -> dict:
    with open(FIXTURES_DIR / "station_information_sample.json", encoding="utf-8") as f:
        return json.load(f)
