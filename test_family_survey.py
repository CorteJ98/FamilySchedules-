"""Offline unit tests for the Family Survey Form (loading the survey file)."""

import json

import pytest

from components.family_survey import load_family_survey

VALID = {
    "address": "350 5th Avenue, New York, NY 10118",
    "child_age": 8,
    "travel_modes": ["walk", "bike"],
    "latest_home_time": "19:00",
    "busy_blocks": {"Mon": [["07:30", "15:30"]]},
}


def write_survey(tmp_path, data):
    path = tmp_path / "survey.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    return str(path)


def test_a_valid_survey_is_loaded(tmp_path):
    survey = load_family_survey(write_survey(tmp_path, VALID))

    assert survey["child_age"] == 8
    assert survey["travel_modes"] == ["walk", "bike"]


def test_a_missing_field_is_reported_by_name(tmp_path):
    data = dict(VALID)
    del data["address"]

    with pytest.raises(ValueError, match="address"):
        load_family_survey(write_survey(tmp_path, data))


def test_an_unknown_travel_mode_is_rejected(tmp_path):
    data = dict(VALID, travel_modes=["walk", "helicopter"])

    with pytest.raises(ValueError, match="helicopter"):
        load_family_survey(write_survey(tmp_path, data))


def test_the_sample_survey_in_the_repository_is_valid():
    survey = load_family_survey("family_survey.json")

    assert "synthetic" in survey["family_name"]
