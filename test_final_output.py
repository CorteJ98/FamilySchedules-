"""Offline unit tests for Final Output (saving the approved plan)."""

from components.final_output import save_final_plan


def test_the_plan_is_saved_to_the_file(tmp_path):
    path = tmp_path / "plan.txt"

    save_final_plan("WEEKLY ACTIVITY PLAN", str(path))

    assert path.read_text(encoding="utf-8") == "WEEKLY ACTIVITY PLAN\n"


def test_a_missing_folder_is_created(tmp_path):
    path = tmp_path / "output" / "nested" / "plan.txt"

    save_final_plan("plan", str(path))

    assert path.exists()


def test_saving_again_replaces_the_old_plan(tmp_path):
    path = tmp_path / "plan.txt"
    save_final_plan("old plan", str(path))

    save_final_plan("new plan", str(path))

    assert path.read_text(encoding="utf-8") == "new plan\n"
