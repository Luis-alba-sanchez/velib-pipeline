import pytest
import requests

from velib.extract import BASE_URL, fetch_feed


def test_fetch_feed_returns_the_json_payload(fake_session):
    session = fake_session({"data": {"stations": []}})

    assert fetch_feed("station_status", session) == {"data": {"stations": []}}


def test_fetch_feed_calls_the_feed_url_with_a_timeout(fake_session):
    session = fake_session({})

    fetch_feed("station_status", session)

    url, timeout = session.calls[0]
    assert url == f"{BASE_URL}/station_status.json"
    assert timeout is not None


def test_fetch_feed_raises_on_http_error(fake_session):
    session = fake_session({}, status_code=503)

    with pytest.raises(requests.HTTPError):
        fetch_feed("station_status", session)
