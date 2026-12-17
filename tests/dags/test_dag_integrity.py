from pathlib import Path

import pytest

# Airflow ne s'installe pas sous Windows : ces tests sont alors ignorés (et tournent en CI).
pytest.importorskip("airflow")

from airflow.dag_processing.dagbag import DagBag  # noqa: E402

pytestmark = pytest.mark.dags

DAGS_DIR = Path(__file__).parents[2] / "dags"


@pytest.fixture(scope="module")
def dagbag():
    return DagBag(dag_folder=DAGS_DIR)


def test_dags_import_without_errors(dagbag):
    assert dagbag.import_errors == {}


def test_expected_dags_are_present(dagbag):
    assert set(dagbag.dag_ids) == {
        "velib_station_status",
        "velib_station_info",
        "velib_daily_aggregates",
    }


@pytest.mark.parametrize(
    ("dag_id", "schedule"),
    [
        ("velib_station_status", "*/10 * * * *"),
        ("velib_station_info", "@daily"),
        ("velib_daily_aggregates", "30 2 * * *"),
    ],
)
def test_dag_schedule(dagbag, dag_id, schedule):
    assert dagbag.dags[dag_id].schedule == schedule


@pytest.mark.parametrize(
    "dag_id", ["velib_station_status", "velib_station_info", "velib_daily_aggregates"]
)
def test_dag_never_runs_twice_at_once_and_retries(dagbag, dag_id): ...  # corps inchangé
