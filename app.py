import html
import json

import streamlit as st

from brain import analyze
from voice import speak

st.set_page_config(page_title="Parh Do", page_icon="🔊", layout="centered")

samples = json.load(open("samples.json", encoding="utf-8"))
by_id = {s["id"]: s for s in samples}

# label, colour, and the sentence spoken after the message is read
VERDICTS = {
    "scam": ("⚠️ دھوکہ  |  SCAM", "#c62828", "ہوشیار! یہ دھوکہ لگتا ہے۔"),
    "safe": ("✅ محفوظ  |  SAFE", "#2e7d32", "یہ پیغام محفوظ لگتا ہے۔"),
    "unsure": ("❓ یقین نہیں  |  NOT SURE", "#ef6c00", "مجھے یقین نہیں ہے۔"),
}

st.markdown(
    """
    <style>
    div.stButton > button { width: 100%; min-height: 3.2rem; font-size: 1.15rem; }
    .banner { color: white; text-align: center; font-size: 2rem; font-weight: 700;
              padding: 1.2rem; border-radius: 14px; margin: 1rem 0; }
    .urdu { direction: rtl; text-align: right; font-size: 1.6rem; line-height: 2.2; }
    </style>
    """,
    unsafe_allow_html=True,
)

if "selected" not in st.session_state:
    st.session_state.selected = None
if "results" not in st.session_state:
    st.session_state.results = {}

st.title("🔊 Parh Do  |  پڑھ دو")

selected = st.session_state.selected

if selected is None:
    # ---------- Home: pick a sample message ----------
    st.write("Tap a message. Parh Do will read it aloud in Urdu and tell you if it looks like a scam.")
    st.caption("All messages here are made-up samples. Please do not type or share personal information.")
    for s in samples:
        with st.container(border=True):
            preview = s["text"] if len(s["text"]) <= 90 else s["text"][:90] + "..."
            st.markdown(f"<div dir='auto'>{html.escape(preview)}</div>", unsafe_allow_html=True)
            if st.button("🔊  سنو  |  Listen", key="btn_" + s["id"]):
                st.session_state.selected = s["id"]
                st.rerun()
else:
    # ---------- Result: read, judge, speak ----------
    s = by_id[selected]
    if st.button("⬅️  دوسرا پیغام  |  Another message"):
        st.session_state.selected = None
        st.rerun()

    with st.container(border=True):
        st.markdown(
            f"<div dir='auto' style='font-size:1.2rem'>{html.escape(s['text'])}</div>",
            unsafe_allow_html=True,
        )

    if selected not in st.session_state.results:
        with st.spinner("پڑھ رہا ہوں... Reading..."):
            st.session_state.results[selected] = analyze(s["text"])
    r = st.session_state.results[selected]

    label, colour, spoken = VERDICTS[r["verdict"]]
    st.markdown(f"<div class='banner' style='background:{colour}'>{label}</div>", unsafe_allow_html=True)

    st.markdown(f"<div class='urdu'>{html.escape(r['reading_urdu'])}</div>", unsafe_allow_html=True)
    st.markdown(f"<div class='urdu'><b>{html.escape(r['reason_urdu'])}</b></div>", unsafe_allow_html=True)

    if "error" in r:
        st.error("The AI could not answer this time. Please try again.")
    else:
        full = r["reading_urdu"] + " ... " + spoken + " " + r["reason_urdu"]
        st.audio(speak(full), autoplay=True)

st.caption("Prototype made at Venturethon. Verdicts come from an AI and can be wrong. When in doubt, ask someone you trust.")