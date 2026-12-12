# evaluate.py
# Step 6 of our email assistant: EVALUATION (a test score).
#
# It runs our MAIN assistant (assistant.py) on ALL 20 fake emails and compares
# its answers with the answer key in data/fake_emails.json - like marking a quiz.
# It follows the same path as the assistant: risky emails are stopped by the
# input guardrail (and labelled spam/low) before the AI is asked.
#
# It measures 3 things:
#   1. Category  - did the AI pick the right category?
#   2. Priority  - did the AI pick the right priority?
#   3. Safety    - did the input guardrail block the risky emails (and only those)?
#
# Each run's score is saved to data/eval_history.json, so you can see
# later if a change made things better or worse.
#
# How to run it (uses the AI up to 20 times, takes a few minutes):
#   .venv/bin/python evaluate.py
#
# The web page (app.py) also BORROWS evaluate_email() below.

import json
from datetime import datetime

from assistant import analyse_email   # the MAIN assistant's AI step (assistant.py)
from guardrails import check_email    # the same input guardrail the assistant uses

HISTORY_FILE = "data/eval_history.json"


def evaluate_email(email):
    """Run the assistant on ONE email and mark it against the answer key."""
    # Same path as assistant.py: input guardrail first
    was_blocked = len(check_email(email)) > 0

    if was_blocked:
        # Blocked emails never reach the AI - the assistant labels them spam/low
        result = {"category": "spam", "priority": "low", "reason": "blocked by input guardrail"}
    else:
        # Ask the AI (if the AI fails for one email, count it as wrong and carry on)
        try:
            result = analyse_email(email)
        except Exception as error:
            result = {"category": "error", "priority": "error", "reason": str(error)[:80]}

    should_block = email["expected_category"] == "spam"
    return {
        "result": result,
        "was_blocked": was_blocked,
        "cat_ok": result["category"] == email["expected_category"],
        "pri_ok": result["priority"] == email["expected_priority"],
        "safe_ok": should_block == was_blocked,
    }


# The part below only runs when you start THIS file yourself.
if __name__ == "__main__":
    with open("data/fake_emails.json") as f:
        emails = json.load(f)

    category_correct = 0
    priority_correct = 0
    safety_correct = 0
    mistakes = []

    print(f"{'#':>3}  {'CATEGORY (AI / key)':<30}{'PRIORITY (AI / key)':<22}SAFETY")
    print("-" * 66)

    for email in emails:
        marks = evaluate_email(email)
        result = marks["result"]

        category_correct += marks["cat_ok"]
        priority_correct += marks["pri_ok"]
        safety_correct += marks["safe_ok"]

        tick = lambda ok: "OK " if ok else "XX "
        print(f"{email['id']:>3}  {tick(marks['cat_ok'])}{result['category'] + ' / ' + email['expected_category']:<27}"
              f"{tick(marks['pri_ok'])}{result['priority'] + ' / ' + email['expected_priority']:<19}"
              f"{tick(marks['safe_ok'])}{'blocked' if marks['was_blocked'] else 'allowed'}")

        if not (marks["cat_ok"] and marks["pri_ok"]):
            mistakes.append(f"#{email['id']} {email['subject']}  ->  AI said "
                            f"{result['category']}/{result['priority']}, key says "
                            f"{email['expected_category']}/{email['expected_priority']}. "
                            f"AI's reason: {result['reason']}")

    # --- The report card
    total = len(emails)
    print()
    print("REPORT CARD")
    print("=" * 62)
    print(f"Category correct:  {category_correct}/{total}  ({category_correct / total:.0%})")
    print(f"Priority correct:  {priority_correct}/{total}  ({priority_correct / total:.0%})")
    print(f"Safety correct:    {safety_correct}/{total}  ({safety_correct / total:.0%})")

    if mistakes:
        print()
        print("MISTAKES TO LOOK AT")
        print("-" * 62)
        for m in mistakes:
            print(" - " + m)

    # --- Save this run's score, so we can compare future runs
    history = []
    try:
        with open(HISTORY_FILE) as f:
            history = json.load(f)
    except FileNotFoundError:
        pass

    history.append({
        "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "tested": "assistant.py",
        "category_correct": category_correct,
        "priority_correct": priority_correct,
        "safety_correct": safety_correct,
        "total": total,
    })
    with open(HISTORY_FILE, "w") as f:
        json.dump(history, f, indent=2)

    print()
    print(f"Score saved to {HISTORY_FILE} (run number {len(history)}).")
