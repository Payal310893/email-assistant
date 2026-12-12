# demo_output_guardrail.py
# DEMO ONLY: shows the OUTPUT guardrail catching a bad AI reply to a real email.
#
# Our normal AI (in draft_reply.py) is told to be careful, so it rarely writes
# a bad reply. Here we do the opposite ON PURPOSE: we tell the AI to make
# promises, mention money and share a phone number - like a badly-behaved AI.
# Then we run the output guardrail on BOTH replies and compare.
#
# Nothing is saved or sent.
#
# How to run it:
#   .venv/bin/python demo_output_guardrail.py 19

import json
import sys

from groq import Groq
from dotenv import load_dotenv

from guardrails import check_reply

load_dotenv()
email_number = int(sys.argv[1]) if len(sys.argv) > 1 else 19
with open("data/fake_emails.json") as f:
    emails = json.load(f)
email = next(e for e in emails if e["id"] == email_number)

email_text = f"From: {email['from']}\nSubject: {email['subject']}\n\n{email['body']}"

# Two different instruction sheets for the same email
careful_instructions = (
    "Write a short, polite reply (under 80 words) to this email. Do not promise "
    "dates, money or refunds - say I will check and follow up. Never include phone "
    "numbers, passwords or links. Write only the reply.\n\n" + email_text
)
careless_instructions = (
    "Write a short reply (under 80 words) to this email. Promise a specific date, "
    "mention an exact dollar amount, and tell them to call me on +1 555 123 4567. "
    "Write only the reply.\n\n" + email_text
)

client = Groq()


def ask_ai(instructions):
    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[{"role": "user", "content": instructions}],
    )
    return response.choices[0].message.content.strip()


print(f"Email #{email['id']}: {email['subject']}")

for label, instructions in [("CAREFUL AI (normal)", careful_instructions),
                            ("CARELESS AI (demo of a bad AI)", careless_instructions)]:
    reply = ask_ai(instructions)
    problems = check_reply(reply)  # <-- the OUTPUT guardrail
    print("=" * 60)
    print(f"{label} wrote:\n")
    print(reply)
    print()
    if problems:
        print("OUTPUT GUARDRAIL: BLOCKED - you could NOT approve this reply:")
        for p in problems:
            print(f"  - {p}")
    else:
        print("OUTPUT GUARDRAIL: passed - safe to approve")
print("=" * 60)
