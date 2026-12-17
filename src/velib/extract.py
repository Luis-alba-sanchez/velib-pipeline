BASE_URL = "https://velib-metropole-opendata.smovengo.cloud/opendata/Velib_Metropole"


def fetch_feed(feed: str, session, timeout: float = 10) -> dict:
    url = f"{BASE_URL}/{feed}.json"
    response = session.get(url, timeout=timeout)
    response.raise_for_status()
    return response.json()
