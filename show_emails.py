# show_emails.py
# Step 1 of our email assistant: just LOAD the fake em/Users/payalgupta/Coding Agent/email-assistant/show_emails.pyails and PRINT them.
# No AI yet, and no real email account is touched - we only read a local file.

import json  # "json" is a built-in Python tool for reading .json files

# 1. Open the file and turn its text into a Python list of emails
with open("data/fake_emails.json") as f:
    emails = json.load(f)

print(f"Loaded {len(emails)} fake emails.\n")

# 2. Go through the emails one by one and print a short line for each
for email in emails:
    print(f"#{email['id']:>2}  From: {email['from']}")
    print(f"     Subject: {email['subject']}")
    print()
