import os
import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv()
API_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="NivasDesk AI — Warden Portal", page_icon="🏢", layout="wide")

# --- 1. LOGIN GATE ---
if "auth" not in st.session_state:
    st.session_state.auth = None

if not st.session_state.auth:
    st.title("🏢 NivasDesk AI — Warden Triage Portal")
    st.caption("FDE-Style Trilingual Hostel Maintenance Assistant")
    with st.form("login_form"):
        user = st.text_input("Username", value="warden")
        pwd = st.text_input("Password", type="password", value="nivasdesk123")
        if st.form_submit_button("Sign In"):
            res = requests.get(f"{API_URL}/metrics", auth=(user, pwd))
            if res.status_code == 200:
                st.session_state.auth = (user, pwd)
                st.rerun()
            else:
                st.error("Invalid credentials.")
    st.stop()

auth = st.session_state.auth

# --- 2. TOP OBSERVABILITY BAR ---
col_title, col_logout = st.columns([6, 1])
with col_title:
    st.title("🏢 NivasDesk AI — Warden Approval Desk")
with col_logout:
    if st.button("Logout"):
        st.session_state.auth = None
        st.rerun()

metrics = requests.get(f"{API_URL}/metrics", auth=auth).json()
m1, m2, m3, m4, m5 = st.columns(5)
m1.metric("V2 Eval Accuracy", "93.33%", "+8.0% vs V1")
m2.metric("LLM Calls", metrics["total_calls"])
m3.metric("Avg Latency", f"{metrics['avg_latency_ms']} ms")
m4.metric("Est. Cost", f"${metrics['total_cost_usd']:.5f}")
m5.metric("Errors", metrics["error_count"])

st.divider()

# --- 3. MAIN TWO-COLUMN WORKSPACE ---
left_col, right_col = st.columns([5, 7])

with left_col:
    st.subheader("1. Ingest Resident Complaints")
    mode = st.radio("Input Mode", ["Single Message", "Batch WhatsApp Chat (One per line)"], horizontal=True)
    
    sample_choice = st.selectbox(
        "Quick Demo Presets:",
        [
            "Custom Input",
            "Hinglish + PII: bhai 304 washroom ka tap leak ho raha hai call 9876543210",
            "Tenglish Fan: 304 room lo fan tiragatledu current undi kani",
            "Missing Room (Flag): bathroom me paani nahi aa raha hai",
            "Batch + Duplicate (3 Msgs)"
        ]
    )

    default_text = ""
    if "Hinglish + PII" in sample_choice:
        default_text = "bhai 304 washroom ka tap leak ho raha hai subah se plumber bhejo call 9876543210"
    elif "Tenglish Fan" in sample_choice:
        default_text = "304 room lo fan tiragatledu current undi kani"
    elif "Missing Room" in sample_choice:
        default_text = "bathroom me paani nahi aa raha hai"
    elif "Batch + Duplicate" in sample_choice:
        default_text = "bhai 304 washroom ka tap leak ho raha hai\nblock b room 211 me wifi bilkul nahi chal raha\n304 room lo washroom tap leak avuthundi anna"

    raw_input = st.text_area("WhatsApp Complaint Text", value=default_text, height=130)

    if st.button("Extract & Run Guardrails", type="primary", use_container_width=True):
        if raw_input.strip():
            lines = [l.strip() for l in raw_input.splitlines() if l.strip()] if "Batch" in mode or "\n" in raw_input else [raw_input.strip()]
            with st.spinner(f"Processing {len(lines)} message(s) with Gemini 2.5 Flash..."):
                for msg in lines:
                    r = requests.post(f"{API_URL}/ingest", json={"raw_text": msg}, auth=auth)
                    if r.status_code != 200:
                        st.error(f"Error: {r.text}")
            st.rerun()

with right_col:
    st.subheader("2. Warden Human-in-the-Loop Queue")
    tickets = requests.get(f"{API_URL}/tickets", auth=auth).json().get("tickets", [])

    if not tickets:
        st.info("No tickets yet. Submit a sample complaint on the left!")
    else:
        for t in tickets:
            status = t["status"]
            badge = "🟡 PENDING" if status == "PENDING_APPROVAL" else ("🟢 SYNCED TO NOTION" if status == "SYNCED_TO_NOTION" else "⚪ REJECTED")
            with st.container(border=True):
                st.markdown(f"**{t['ticket_id']}** | **{t['urgency']} Urgency** | `{t['category']}` | Conf: `{int(t['confidence_score']*100)}%` — **{badge}**")
                st.caption(f"🔒 Masked Input: {t['masked_text']}")
                st.write(t["english_summary"])

                if t.get("review_reasons"):
                    st.warning(f"⚠️ Guardrail Alert: {', '.join(t['review_reasons'])}")

                if status == "PENDING_APPROVAL":
                    c1, c2, c3, c4 = st.columns(4)
                    room = c1.text_input("Room", value=t["room_number"] or "", key=f"r_{t['ticket_id']}")
                    block = c2.text_input("Block", value=t["block"] or "", key=f"b_{t['ticket_id']}")
                    cat = c3.selectbox("Category", ["Plumbing", "Electrical", "Wi-Fi", "Housekeeping", "Other"], index=["Plumbing", "Electrical", "Wi-Fi", "Housekeeping", "Other"].index(t["category"]), key=f"c_{t['ticket_id']}")
                    urg = c4.selectbox("Urgency", ["High", "Medium", "Low"], index=["High", "Medium", "Low"].index(t["urgency"]), key=f"u_{t['ticket_id']}")

                    b1, b2 = st.columns([3, 1])
                    if b1.button("✅ Approve & Sync to Notion", key=f"app_{t['ticket_id']}", type="primary", use_container_width=True):
                        payload = {"room_number": room or None, "block": block or None, "category": cat, "urgency": urg}
                        res = requests.post(f"{API_URL}/tickets/{t['ticket_id']}/approve", json=payload, auth=auth)
                        if res.status_code == 200:
                            st.rerun()
                        else:
                            st.error(f"Notion sync failed: {res.text}")
                    if b2.button("Reject", key=f"rej_{t['ticket_id']}", use_container_width=True):
                        requests.post(f"{API_URL}/tickets/{t['ticket_id']}/reject", auth=auth)
                        st.rerun()

                elif status == "SYNCED_TO_NOTION":
                    st.code(f"Student Reply: {t['resident_reply_draft']}\nVendor Dispatch: {t['vendor_dispatch_draft']}", language="text")
                    if t.get("notion_url"):
                        st.markdown(f"[↗ Open Ticket in Notion]({t['notion_url']})")
