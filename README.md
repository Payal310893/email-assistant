# Email Assistant

A practice AI email assistant built while learning Python and AI. It works on **20 fake emails** only and never sends anything.

## What it does
- **Summary** of each email
- **Category** (work, personal, finance, newsletter, spam, support) and **priority** (high, medium, low)
- **Draft reply**, with **human approval** (approve, edit or reject)
- **Guardrails**: an input check stops scam and trick emails before the AI reads them, and an output check stops risky replies (money, phone numbers, passwords, links)
- **Evaluation**: a test score against an answer key

## Files
| File | Purpose |
|---|---|
| `app.py` | Streamlit web page |
| `assistant.py` | Main assistant (one AI request per email) |
| `guardrails.py` | Input and output safety checks |
| `evaluate.py` | Test score against the answer key |
| `check_guardrails.py` | Tests the guardrails without AI |
| `data/fake_emails.json` | 20 fake emails with the answer key |

## Run it locally
```
pip install -r requirements.txt
echo "GROQ_API_KEY=your-key" > .env
streamlit run app.py
```

Uses the Groq API (`openai/gpt-oss-120b`).
