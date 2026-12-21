"""Offline unit tests for Human Review (the person approves or rejects the plan)."""

import pytest

from components.human_review import human_review

PLAN = "WEEKLY ACTIVITY PLAN\nMonday: Play at Sample Park"


def answer_with(monkeypatch, text):
    monkeypatch.setattr("builtins.input", lambda prompt="": text)


@pytest.mark.parametrize("reply", ["y", "Y", "yes", "YES", "  y  "])
def test_yes_answers_approve_the_plan(monkeypatch, reply):
    answer_with(monkeypatch, reply)

    assert human_review(PLAN, auto_approve=False) is True


@pytest.mark.parametrize("reply", ["n", "no", "", "maybe", "approve"])
def test_anything_else_rejects_the_plan(monkeypatch, reply):
    answer_with(monkeypatch, reply)

    assert human_review(PLAN, auto_approve=False) is False


def test_the_plan_is_shown_to_the_reviewer(monkeypatch, capsys):
    answer_with(monkeypatch, "n")

    human_review(PLAN, auto_approve=False)

    assert "Monday: Play at Sample Park" in capsys.readouterr().out


def test_auto_approve_approves_without_asking(monkeypatch, capsys):
    def should_not_be_called(prompt=""):
        raise AssertionError("a person should not be asked in auto-approve mode")

    monkeypatch.setattr("builtins.input", should_not_be_called)

    assert human_review(PLAN, auto_approve=True) is True
    assert "no person reviewed" in capsys.readouterr().out
