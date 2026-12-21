"""Offline unit tests for the Nearby Places Lookup (including the backup fallback).

The internet is replaced by a fake, so these tests never contact a server.
"""

import requests

from components import nearby_places
from components.nearby_places import BACKUP_PLACES, find_nearby_places

HOME = (40.7484, -73.9857)


class FakeResponse:
    """A stand-in for a web response."""

    def __init__(self, data=None, json_error=False):
        self._data = data
        self._json_error = json_error

    def raise_for_status(self):
        pass

    def json(self):
        if self._json_error:
            raise ValueError("not JSON")
        return self._data


def node(name, lat=40.75, lon=-73.98, leisure="park"):
    return {"type": "node", "lat": lat, "lon": lon,
            "tags": {"name": name, "leisure": leisure}}


def test_uses_places_from_the_first_working_server(monkeypatch):
    monkeypatch.setattr(
        nearby_places.requests, "post",
        lambda url, **kw: FakeResponse({"elements": [node("Test Park")]}))

    places = find_nearby_places(*HOME)

    assert [p["name"] for p in places] == ["Test Park"]
    assert places[0]["type"] == "park"


def test_tries_the_next_server_when_one_fails(monkeypatch):
    calls = []

    def fake_post(url, **kwargs):
        calls.append(url)
        if len(calls) == 1:
            raise requests.ConnectionError("server down")
        return FakeResponse({"elements": [node("Second Server Park")]})

    monkeypatch.setattr(nearby_places.requests, "post", fake_post)

    places = find_nearby_places(*HOME)

    assert len(calls) == 2
    assert places[0]["name"] == "Second Server Park"


def test_falls_back_to_backup_places_when_every_server_fails(monkeypatch, capsys):
    def always_fail(url, **kwargs):
        raise requests.ConnectionError("server down")

    monkeypatch.setattr(nearby_places.requests, "post", always_fail)

    places = find_nearby_places(*HOME)

    assert [p["name"] for p in places] == [p["name"] for p in BACKUP_PLACES]
    assert "BACKUP" in capsys.readouterr().out


def test_falls_back_to_backup_places_when_replies_are_not_json(monkeypatch):
    monkeypatch.setattr(
        nearby_places.requests, "post",
        lambda url, **kw: FakeResponse(json_error=True))

    places = find_nearby_places(*HOME)

    assert [p["name"] for p in places] == [p["name"] for p in BACKUP_PLACES]


def test_falls_back_to_backup_places_when_no_usable_places_come_back(monkeypatch, capsys):
    unnamed = {"type": "node", "lat": 40.75, "lon": -73.98,
               "tags": {"leisure": "park"}}
    monkeypatch.setattr(
        nearby_places.requests, "post",
        lambda url, **kw: FakeResponse({"elements": [unnamed]}))

    places = find_nearby_places(*HOME)

    assert [p["name"] for p in places] == [p["name"] for p in BACKUP_PLACES]
    assert "BACKUP" in capsys.readouterr().out


def test_changing_the_result_does_not_change_the_backup_list(monkeypatch):
    def always_fail(url, **kwargs):
        raise requests.ConnectionError("server down")

    monkeypatch.setattr(nearby_places.requests, "post", always_fail)
    original_name = BACKUP_PLACES[0]["name"]

    places = find_nearby_places(*HOME)
    places[0]["name"] = "CHANGED"

    assert BACKUP_PLACES[0]["name"] == original_name


def test_skips_duplicate_names_and_uses_the_center_of_areas(monkeypatch):
    area = {"type": "way", "center": {"lat": 40.76, "lon": -73.97},
            "tags": {"name": "Big Park", "leisure": "park"}}
    elements = [node("Same Name"), node("Same Name"), area]
    monkeypatch.setattr(
        nearby_places.requests, "post",
        lambda url, **kw: FakeResponse({"elements": elements}))

    places = find_nearby_places(*HOME)

    assert [p["name"] for p in places] == ["Same Name", "Big Park"]
    assert places[1]["lat"] == 40.76 and places[1]["lon"] == -73.97


def test_returns_at_most_15_places(monkeypatch):
    elements = [node("Park %d" % i) for i in range(30)]
    monkeypatch.setattr(
        nearby_places.requests, "post",
        lambda url, **kw: FakeResponse({"elements": elements}))

    assert len(find_nearby_places(*HOME)) == 15
