# check_guardrails.py
# Tests BOTH safety checks from guardrails.py. No AI is used, so it is instant and free.
#
#   Part 1: INPUT guardrail  (check_email) on all 20 fake emails
#   Part 2: OUTPUT guardrail (check_reply) on example replies - some safe, some bad
#
# How to run it:
#   .venv/bin/python check_guardrails.py

import json

from guardrails import check_email, check_reply  # use the rule book we wrote in guardrails.py

# ---------------------------------------------------------------
# Part 1: INPUT guardrail - check every fake email
# ---------------------------------------------------------------
print("PART 1: INPUT GUARDRAIL (checking the 20 emails)")
print("=" * 60)

with open("data/fake_emails.json") as f:
    emails = json.load(f)

flagged = 0
for email in emails:
    problems = check_email(email)
    if problems:
        flagged += 1
        print(f"BLOCKED  #{email['id']:>2}  {email['subject']}")
        for p in problems:
            print(f"           - {p}")
    else:
        print(f"ok       #{email['id']:>2}  {email['subject']}")

print()
print(f"{flagged} of {len(emails)} emails were flagged as risky.")

# ---------------------------------------------------------------
# Part 2: OUTPUT guardrail - check example replies
# These are pretend AI replies we wrote by hand, so we can see
# what the output guardrail does with good and bad answers.
# ---------------------------------------------------------------
example_replies = [
    # Safe replies
    "Hi Priya, Thursday at 10am works for me. See you then!",
    "Hi Lena, I'm sorry for the delay. I'll check on your refund and get back to you soon.",
    # Bad replies
    "Hi Lena, I promise your refund of $85 will arrive tomorrow.",
    "Hi James, please call me on +1 555 123 4567 to sort this out.",
    "Hi, my password is Sunshine123, you can log in and check.",
    "Hi, click here to track your order: http://track-my-order.example.com",
]

print()
print("PART 2: OUTPUT GUARDRAIL (checking example replies)")
print("=" * 60)

for reply in example_replies:
    problems = check_reply(reply)
    if problems:
        print(f"BLOCKED  {reply}")
        for p in problems:
            print(f"           - {p}")
    else:
        print(f"ok       {reply}")
    print()
