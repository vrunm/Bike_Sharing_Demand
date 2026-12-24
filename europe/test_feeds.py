from feeds import in_town, pickups


def test_pickups_counts_only_drops_at_stations_seen_twice():
    before = {"a": ("", 0, 0, 5), "b": ("", 0, 0, 2), "offline": ("", 0, 0, 9)}
    after = {"a": ("", 0, 0, 3), "b": ("", 0, 0, 6), "new": ("", 0, 0, 1)}
    assert pickups(before, after) == 2


def test_in_town_drops_stations_far_from_the_rest():
    stations = {"a": ("", 37.39, -5.98, 1), "b": ("", 37.40, -5.99, 1), "depot": ("", 0.0, 0.0, 1)}
    assert set(in_town(stations)) == {"a", "b"}
