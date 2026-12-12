import html
import json
import random

import streamlit as st

from brain import analyze
from voice import speak

st.set_page_config(page_title="Parh Do", page_icon="🔊", layout="centered")

samples = json.load(open("samples.json", encoding="utf-8"))
by_id = {s["id"]: s for s in samples}
shuffled = samples[:]
random.Random(7).shuffle(shuffled)  # fixed shuffle: mixes scams and safe messages

VERDICTS = {
    "scam": (
        "⚠️",
        "دھوکہ  |  SCAM",
        "#C62828",
        "ہوشیار! یہ دھوکہ لگتا ہے۔",
    ),
    "safe": (
        "✅",
        "محفوظ  |  SAFE",
        "#15803D",
        "یہ پیغام محفوظ لگتا ہے۔",
    ),
    "unsure": (
        "❓",
        "یقین نہیں  |  NOT SURE",
        "#E08600",
        "مجھے یقین نہیں ہے۔",
    ),
}

css = open("styles.css", encoding="utf-8").read()
st.markdown("<style>" + css + "</style>", unsafe_allow_html=True)

for key, default in (("selected", None), ("results", {})):
    if key not in st.session_state:
        st.session_state[key] = default


def show_verdict(r):
    icon, label, colour, spoken = VERDICTS[r["verdict"]]
    st.markdown(
        f"<div class='banner' style='background:{colour}'><span>{icon}</span><span>{label}</span></div>",
        unsafe_allow_html=True,
    )
    if r.get("reading_urdu"):
        st.markdown(
            f"<div class='card'><div class='label'>What it says</div>"
            f"<div class='urdu'>{html.escape(r['reading_urdu'])}</div></div>",
            unsafe_allow_html=True,
        )
    if r.get("reason_urdu"):
        st.markdown(
            f"<div class='card reason'><div class='label'>What to do</div>"
            f"<div class='urdu'><b>{html.escape(r['reason_urdu'])}</b></div></div>",
            unsafe_allow_html=True,
        )
    if "error" in r:
        st.error("The AI could not answer this time. Please try again.")
    else:
        full = r["reading_urdu"] + " ... " + spoken + " " + r["reason_urdu"]
        st.audio(speak(full), autoplay=True)


st.markdown(
    "<div class='hero'>"
    "<div class='name'>Parh Do</div>"
    "<div class='urdu-name'>پڑھ دو</div>"
    "<div class='tag'>Hear any message in Urdu, and know if it's a scam.</div>"
    "</div>",
    unsafe_allow_html=True,
)

selected = st.session_state.selected

if selected is None:
    # ---------- Home: pick a sample message ----------
    st.markdown(
        "<div class='steps'>"
        "<div class='step'><div class='num'>1</div><div class='txt'>Tap a message</div></div>"
        "<div class='step'><div class='num'>2</div><div class='txt'>Listen in Urdu</div></div>"
        "<div class='step'><div class='num'>3</div><div class='txt'>Check the colour</div></div>"
        "</div>",
        unsafe_allow_html=True,
    )
    st.caption("All messages here are made-up samples. Please do not type or share personal information.")
    for s in shuffled:
        with st.container(border=True):
            preview = s["text"] if len(s["text"]) <= 90 else s["text"][:90] + "..."
            st.markdown(
                f"<span class='chip'>{html.escape(s['lang'])}</span>"
                f"<div class='msg' dir='auto'>{html.escape(preview)}</div>",
                unsafe_allow_html=True,
            )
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
            f"<span class='chip'>{html.escape(s['lang'])}</span>"
            f"<div class='msg' dir='auto'>{html.escape(s['text'])}</div>",
            unsafe_allow_html=True,
        )

    if selected not in st.session_state.results:
        with st.spinner("پڑھ رہا ہوں... Reading..."):
            st.session_state.results[selected] = analyze(s["text"])
    show_verdict(st.session_state.results[selected])

st.markdown(
    "<div class='foot'>Prototype made at Venturethon. Verdicts come from an AI and can be wrong. "
    "When in doubt, ask someone you trust.</div>",
    unsafe_allow_html=True,
)