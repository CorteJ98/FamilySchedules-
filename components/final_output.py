"""Step 9: Final Output (human step: family receives the approved plan)."""

import os


def save_final_plan(plan_text, path):
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(plan_text + "\n")
