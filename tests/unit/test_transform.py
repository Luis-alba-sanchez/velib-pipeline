from velib.transform import fill_rate


def test_fill_rate_is_bikes_divided_by_capacity():
    assert fill_rate(bikes_available=10, capacity=20) == 0.5


def test_fill_rate_is_none_when_capacity_is_zero():
    assert fill_rate(bikes_available=0, capacity=0) is None
