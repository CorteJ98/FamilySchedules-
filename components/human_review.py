"""Step 8: Human Review (human step)."""


def human_review(plan_text, auto_approve):
    print("")
    print("=" * 60)
    print(plan_text)
    print("=" * 60)
    if auto_approve:
        print("(--auto-approve was used, so no person reviewed this plan.)")
        return True
    answer = input("Approve this plan? Type y for yes or n for no: ").strip().lower()
    return answer in ("y", "yes")
