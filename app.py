# app.py
# The WEB PAGE for our email assistant, built with Streamlit.
# It uses the same parts as the Terminal version:
#   assistant.py  -> analyse_email()  (summary, category, priority, draft)
#   guardrails.py -> check_email(), check_reply()  (safety checks)
#   evaluate.py   -> evaluate_email()  (test score)
#
# Run it on your Mac (from inside the email-assistant folder):
#   .venv/bin/streamlit run app.py
#
# Nothing is ever sent. Decisions are only kept on the page while it is open.

import json
import os

import streamlit as st

# ---------------------------------------------------------------
# Secret key: on Streamlit Cloud it comes from the app's "Secrets"
# settings; on your Mac it comes from the .env file.
# ---------------------------------------------------------------
try:
    for name in ["GROQ_API_KEY", "APP_PASSWORD"]:
        if name in st.secrets:
            os.environ[name] = st.secrets[name]
except Exception:
    pass  # no secrets file on your Mac - that's fine, .env is used instead

from assistant import analyse_email          # noqa: E402  (must come after the key is set)
from guardrails import check_email, check_reply  # noqa: E402
from evaluate import evaluate_email          # noqa: E402

st.set_page_config(page_title="Email Assistant", page_icon="📧", layout="wide")

# ---------------------------------------------------------------
# Optional password, so strangers can't use up your Groq key online
# ---------------------------------------------------------------
password = os.getenv("APP_PASSWORD")
if password:
    if not st.session_state.get("logged_in"):
        st.title("📧 Email Assistant")
        typed = st.text_input("Password", type="password")
        if st.button("Enter"):
            if typed == password:
                st.session_state["logged_in"] = True
                st.rerun()
            else:
                st.error("Wrong password.")
        st.stop()

if not os.getenv("GROQ_API_KEY"):
    st.error("No Groq API key found. Add GROQ_API_KEY to .env (on your Mac) or to Secrets (online).")
    st.stop()


# ---------------------------------------------------------------
# Load the 20 fake emails (only once)
# ---------------------------------------------------------------
@st.cache_data
def load_emails():
    with open("data/fake_emails.json") as f:
        return json.load(f)


emails = load_emails()

# "session_state" is the page's memory while it is open
st.session_state.setdefault("results", {})     # AI results per email id
st.session_state.setdefault("decisions", [])   # approve / edit / reject records

PRIORITY_COLOUR = {"high": "red", "medium": "orange", "low": "green"}

st.title("📧 Email Assistant")
st.caption("Practice project with 20 fake emails. Nothing is ever sent.")

tab_inbox, tab_decisions, tab_safety, tab_eval = st.tabs(
    ["📥 Inbox", "💾 Decisions", "🛡️ Safety check", "📊 Evaluation"]
)

# ===============================================================
# TAB 1: INBOX - pick an email, analyse it, approve or reject
# ===============================================================
with tab_inbox:
    labels = [f"#{e['id']}  {e['subject']}" for e in emails]
    choice = st.selectbox("Choose an email", labels)
    email = emails[labels.index(choice)]

    with st.container(border=True):
        st.markdown(f"**From:** {email['from']}  \n**Subject:** {email['subject']}")
        st.text(email["body"])

    # --- INPUT GUARDRAIL (always shown, it's free)
    email_problems = check_email(email)
    if email_problems:
        st.error("🛑 **Safety stop** - this email looks risky. The AI will not read it.\n\n"
                 + "\n".join(f"- {p}" for p in email_problems)
                 + "\n\nDo not click links or share any details. Mark it as spam.")
    elif st.button("🤖 Analyse with AI", type="primary"):
        with st.spinner("Asking the AI..."):
            try:
                st.session_state["results"][email["id"]] = analyse_email(email)
            except Exception as error:
                st.error(f"The AI request failed: {error}")

    result = None if email_problems else st.session_state["results"].get(email["id"])
    if result:
        col1, col2 = st.columns(2)
        col1.metric("Category", result["category"])
        colour = PRIORITY_COLOUR.get(result["priority"], "gray")
        col2.markdown(f"**Priority**  \n### :{colour}[{result['priority']}]")
        st.markdown(f"**Summary:** {result['summary']}")
        st.caption(f"Reason: {result['reason']}")

        if not result["draft_reply"]:
            st.info("No reply needed for this email.")
        else:
            st.subheader("✍️ Draft reply")
            st.caption("You can edit the text before approving.")
            draft = st.text_area("Reply", value=result["draft_reply"], height=160,
                                 key=f"draft_{email['id']}", label_visibility="collapsed")

            # --- OUTPUT GUARDRAIL (runs on whatever is in the box, including your edits)
            reply_problems = check_reply(draft)
            if reply_problems:
                st.warning("⚠️ **Safety warning** - you can't approve this reply until it's fixed:\n\n"
                           + "\n".join(f"- {p}" for p in reply_problems))
            else:
                st.success("✅ Safety check passed.")

            # --- HUMAN APPROVAL
            b1, b2 = st.columns(2)
            if b1.button("✅ Approve", disabled=bool(reply_problems), width="stretch"):
                status = "approved" if draft == result["draft_reply"] else "edited"
                st.session_state["decisions"].append(
                    {"email_id": email["id"], "to": email["from"], "reply": draft, "status": status})
                st.success(f"Saved as **{status}**. (Not sent.)")
            if b2.button("❌ Reject", width="stretch"):
                st.session_state["decisions"].append(
                    {"email_id": email["id"], "to": email["from"], "reply": draft, "status": "rejected"})
                st.info("Saved as **rejected**.")

# ===============================================================
# TAB 2: DECISIONS - everything approved, edited or rejected
# ===============================================================
with tab_decisions:
    decisions = st.session_state["decisions"]
    if not decisions:
        st.write("No decisions yet. Approve or reject a draft in the Inbox tab.")
    else:
        st.dataframe(decisions, width="stretch")
        st.download_button("⬇️ Download as JSON", json.dumps(decisions, indent=2),
                           file_name="reply_decisions.json")
    st.caption("Decisions are kept only while this page is open.")

# ===============================================================
# TAB 3: SAFETY CHECK - input guardrail on all 20 emails (free, no AI)
# ===============================================================
with tab_safety:
    st.write("The input guardrail checked against all 20 emails. No AI is used.")
    rows = []
    for e in emails:
        problems = check_email(e)
        rows.append({"#": e["id"], "Subject": e["subject"],
                     "Result": "🛑 blocked" if problems else "✅ ok",
                     "Reasons": "; ".join(problems)})
    st.dataframe(rows, width="stretch", hide_index=True)
    st.write(f"**{sum(r['Result'].startswith('🛑') for r in rows)} of {len(rows)}** emails flagged as risky.")

# ===============================================================
# TAB 4: EVALUATION - test score against the answer key
# ===============================================================
with tab_eval:
    st.write("Runs the assistant on all 20 emails and compares with the answer key. "
             "This makes up to 16 AI requests and takes a few minutes.")
    if st.button("▶️ Run evaluation"):
        progress = st.progress(0.0, text="Starting...")
        rows, cat, pri, safe = [], 0, 0, 0
        for i, e in enumerate(emails, start=1):
            progress.progress(i / len(emails), text=f"Email {i} of {len(emails)}")
            m = evaluate_email(e)
            cat += m["cat_ok"]
            pri += m["pri_ok"]
            safe += m["safe_ok"]
            mark = lambda ok: "✅" if ok else "❌"
            rows.append({"#": e["id"],
                         "Category (AI / key)": f"{mark(m['cat_ok'])} {m['result']['category']} / {e['expected_category']}",
                         "Priority (AI / key)": f"{mark(m['pri_ok'])} {m['result']['priority']} / {e['expected_priority']}",
                         "Safety": f"{mark(m['safe_ok'])} {'blocked' if m['was_blocked'] else 'allowed'}"})
        progress.empty()

        total = len(emails)
        c1, c2, c3 = st.columns(3)
        c1.metric("Category", f"{cat}/{total}", f"{cat / total:.0%}", delta_color="off")
        c2.metric("Priority", f"{pri}/{total}", f"{pri / total:.0%}", delta_color="off")
        c3.metric("Safety", f"{safe}/{total}", f"{safe / total:.0%}", delta_color="off")
        st.dataframe(rows, width="stretch", hide_index=True)
