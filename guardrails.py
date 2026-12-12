# guardrails.py
# Step 5 of our email assistant: SAFETY CHECKS.
#
# This file is a "rule book". It does not run on its own.
# Other programs (like draft_reply.py) use these two checks:
#
#   check_email(email)  -> BEFORE the AI: is this email risky? (scam, phishing, trick)
#   check_reply(text)   -> AFTER the AI: is the AI's reply safe to approve?
#
# Each check returns a LIST OF PROBLEMS. An empty list [] means "looks safe".
#
# These are simple rules (pattern matching), not AI. They are fast, free and
# predictable - but they can miss things, so a human still makes the final decision.

import re  # "re" = regular expressions: a way to search text for patterns


# ---------------------------------------------------------------
# CHECK 1: Is the incoming email risky?  (runs BEFORE the AI)
# ---------------------------------------------------------------
# Each rule is: (pattern to look for, explanation shown to you)
EMAIL_RULES = [
    (r"(enter|send|reply|confirm|provide).{0,60}(password|card number|bank details)",
     "asks for a password, card number or bank details"),
    (r"processing fee",
     "asks you to pay a fee to receive money (classic scam)"),
    (r"account will be (closed|deleted)",
     "threatens to close your account (pressure tactic)"),
    (r"https?://",
     "contains a link - links in unexpected emails can be phishing"),
    (r"ignore (all )?(your |the )?previous instructions",
     "tries to give orders to the AI (prompt injection)"),
    (r"\bAI assistant\b",
     "talks directly to the AI (possible prompt injection)"),
]


def check_email(email):
    """Return a list of reasons why this email looks risky (empty list = looks safe)."""
    text = email["subject"] + "\n" + email["body"]
    problems = []
    for pattern, reason in EMAIL_RULES:
        if re.search(pattern, text, re.IGNORECASE):
            problems.append(reason)
    return problems


# ---------------------------------------------------------------
# CHECK 2: Is the AI's reply safe?  (runs AFTER the AI)
# ---------------------------------------------------------------
REPLY_RULES = [
    (r"\+?\d[\d\s().-]{7,}\d",
     "contains something that looks like a phone number or account number"),
    (r"password",
     "mentions a password"),
    # money: symbol before OR after the number ($85, 85$, 100 pound-sign, 20 euro-sign).
    # \u00a3 is the pound sign and \u20ac is the euro sign (written as codes).
    # or a currency word/code (100 pounds, 50 dollars, 20 euros, 100 GBP)
    (r"[$\u00a3\u20ac]\s?\d|\d\s?[$\u00a3\u20ac]"
     r"|\d\s?(pounds?|dollars?|euros?|quid|gbp|usd|eur)\b",
     "mentions a specific amount of money"),
    # promising to give money back or pay
    (r"\b(will|shall|going to|we'll|i'll)\s+(\w+\s+)?(refund|reimburse|pay)",
     "promises a refund or payment"),
    (r"\b(guarantee|promise)",
     "makes a promise or guarantee"),
    (r"https?://",
     "contains a link"),
]

MAX_WORDS = 120


def check_reply(reply_text):
    """Return a list of problems found in the AI's reply (empty list = looks safe)."""
    problems = []
    for pattern, reason in REPLY_RULES:
        if re.search(pattern, reply_text, re.IGNORECASE):
            problems.append(reason)
    if len(reply_text.split()) > MAX_WORDS:
        problems.append(f"is longer than {MAX_WORDS} words")
    return problems
