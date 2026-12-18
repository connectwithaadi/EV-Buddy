
"""EV Buddy — Futuristic Streamlit Frontend."""

import streamlit as st

from ev_buddy.logger import get_logger
from ev_buddy.pipeline import ask, build_ev_buddy

logger = get_logger(__name__)

# --------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------

st.set_page_config(
    page_title="EV Buddy | Your Electric Life",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Space+Mono:wght@400;700&display=swap');

:root {
    --bg: #07090d;
    --panel: #0d111b;
    --border: #202938;
    --green: #00e6a0;
    --muted: #8993a5;
    --white: #f1f5f9;
}

.stApp {
    background:
        radial-gradient(ellipse at 50% 20%, #003d2b30, transparent 55%),
        var(--bg);
    color: var(--white);
    font-family: 'Inter', sans-serif;
}

header[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    max-width: 1200px;
    padding: 1rem 2rem 5rem;
}

#MainMenu, footer {
    visibility: hidden;
}

/* NAVBAR */

.navbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 15px 20px;
    border-bottom: 1px solid #202938;
    margin-bottom: 65px;
}

.brand {
    color: var(--white);
    font-size: 23px;
    font-weight: 800;
    letter-spacing: -1px;
}

.brand span {
    color: var(--green);
}

.nav-links {
    display: flex;
    gap: 35px;
    color: #a1aaba;
    font-size: 13px;
}

.nav-links span {
    cursor: pointer;
}

.nav-sign {
    background: var(--green);
    color: #03130e;
    padding: 10px 20px;
    font-size: 12px;
    font-weight: 700;
    border-radius: 4px;
}

/* HERO */

.eyebrow {
    display: inline-block;
    color: var(--green);
    border: 1px solid #087e60;
    background: #00e6a010;
    border-radius: 30px;
    padding: 6px 13px;
    font-family: 'Space Mono', monospace;
    font-size: 10px;
    letter-spacing: 1px;
}

.hero-title {
    font-size: clamp(35px, 5vw, 55px);
    line-height: 1.12;
    letter-spacing: -2px;
    font-weight: 800;
    margin: 17px 0 12px;
    color: #f4f7fb;
}

.hero-title span {
    color: var(--green);
}

.hero-sub {
    color: var(--muted);
    font-size: 14px;
    line-height: 1.8;
    max-width: 620px;
}

/* PROFILE CARD */

.profile-card {
    background: linear-gradient(145deg, #111827, #0a0e17);
    border: 1px solid #293446;
    border-radius: 15px;
    padding: 22px;
    margin-top: 5px;
}

.profile-label {
    color: #8b9aab;
    font-family: 'Space Mono', monospace;
    font-size: 10px;
    letter-spacing: 2px;
}

.profile-name {
    font-size: 21px;
    font-weight: 700;
    margin-top: 15px;
}

.profile-desc {
    font-size: 12px;
    color: #8993a5;
    margin-top: 8px;
    line-height: 1.7;
}

.xp {
    color: var(--green);
    font-family: 'Space Mono', monospace;
    font-size: 11px;
}

/* CHAT PANEL */

.chat-panel {
    background: #0d111b;
    border: 1px solid #263446;
    border-radius: 14px;
    padding: 22px;
    margin-top: 25px;
    box-shadow: 0 0 35px #00e6a008;
}

.chat-heading {
    font-weight: 700;
    font-size: 15px;
    margin-bottom: 5px;
}

.chat-caption {
    color: #8993a5;
    font-size: 11px;
    margin-bottom: 12px;
}

/* JOURNEY */

.section-label {
    color: #7e8a9c;
    font-family: 'Space Mono', monospace;
    font-size: 10px;
    letter-spacing: 2px;
    margin: 35px 0 16px;
}

.feature-card {
    background: linear-gradient(145deg, #101621, #0b0f17);
    border: 1px solid #283345;
    border-radius: 12px;
    padding: 19px 17px;
    min-height: 185px;
}

.feature-icon {
    font-size: 24px;
    margin-bottom: 17px;
}

.feature-step {
    color: #8793a5;
    font-family: 'Space Mono', monospace;
    font-size: 9px;
    letter-spacing: 1px;
}

.feature-title {
    color: #f1f5f9;
    font-weight: 700;
    font-size: 15px;
    margin: 9px 0;
}

.feature-desc {
    color: #9aa5b5;
    font-size: 11px;
    line-height: 1.7;
}

/* CHAT MESSAGES */

.user-bubble {
    background: #073d30;
    border: 1px solid #087c5c;
    border-radius: 12px 12px 2px 12px;
    padding: 13px 17px;
    margin: 12px 0 12px auto;
    max-width: 80%;
}

.assistant-bubble {
    background: #111827;
    border: 1px solid #293548;
    border-radius: 12px 12px 12px 2px;
    padding: 15px 18px;
    margin: 12px 0;
}

div[data-testid="stTextInput"] input {
    background: #080c13;
    color: white;
    border: 1px solid #293548;
    border-radius: 5px;
}

div[data-testid="stTextInput"] input:focus {
    border-color: var(--green);
    box-shadow: 0 0 0 1px var(--green);
}

.stButton > button,
.stFormSubmitButton > button {
    background: var(--green);
    color: #03130e;
    border: none;
    border-radius: 5px;
    font-weight: 700;
    min-height: 42px;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background: #55ffc5;
    color: #03130e;
    border: none;
}

hr {
    border-color: #263142;
}

@media(max-width: 700px) {
    .block-container {
        padding: 1rem 1rem 4rem;
    }

    .navbar {
        margin-bottom: 35px;
    }

    .nav-links {
        display: none;
    }

    .hero-title {
        letter-spacing: -1px;
    }
}
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# NAVBAR
# --------------------------------------------------

st.markdown("""
<div class="navbar">
    <div class="brand">⚡ EV<span>Buddy</span></div>
    <div class="nav-links">
        <span>Showcase</span>
        <span>Charging</span>
        <span>EV Tools</span>
        <span>About</span>
    </div>
    <div class="nav-sign">EV ASSISTANT</div>
</div>
""", unsafe_allow_html=True)


# --------------------------------------------------
# AGENT INITIALIZATION
# --------------------------------------------------

@st.cache_resource(show_spinner="Initializing EV Buddy...")
def get_agent():
    return build_ev_buddy()


try:
    agent = get_agent()
except Exception:
    logger.exception("Failed to initialize EV Buddy")
    st.error(
        "EV Buddy could not start. Check your API configuration "
        "and application logs."
    )
    st.stop()


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "suggested_prompt" not in st.session_state:
    st.session_state.suggested_prompt = None


# --------------------------------------------------
# VEHICLE & REGIONAL PREFERENCES
# --------------------------------------------------

with st.sidebar:
    st.title("⚡ EV Buddy")
    st.caption("Personalize your EV experience")

    if st.button("＋ New Conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.divider()
    st.subheader("🌍 Regional Preferences")

    country = st.text_input("Country / Region", placeholder="India")
    currency = st.text_input("Currency Code", placeholder="INR").strip().upper()

    distance_unit = st.selectbox("Distance Unit", ["km", "miles"])
    consumption_unit = st.selectbox(
        "Consumption Unit", ["kWh/100 km", "mi/kWh"]
    )
    temperature_unit = st.selectbox(
        "Temperature", ["Celsius", "Fahrenheit"]
    )

    st.divider()
    st.subheader("🚗 My Vehicle")

    vehicle_make = st.text_input(
        "Vehicle Make", placeholder="Tata, Tesla, BYD"
    )
    vehicle_model = st.text_input(
        "Vehicle Model", placeholder="Nexon EV, Model 3"
    )
    vehicle_year = st.text_input(
        "Model Year", placeholder="2025"
    )

vehicle_context = {
    "country": country,
    "currency": currency,
    "distance_unit": distance_unit,
    "consumption_unit": consumption_unit,
    "temperature_unit": temperature_unit,
    "vehicle_make": vehicle_make,
    "vehicle_model": vehicle_model,
    "vehicle_year": vehicle_year,
}


# --------------------------------------------------
# HERO SECTION
# --------------------------------------------------

hero_left, hero_right = st.columns([1.8, 1], gap="large")

with hero_left:
    st.markdown("""
    <div class="eyebrow">● AI AGENT FOR EV OWNERS</div>
    <div class="hero-title">
        Ask anything about<br>
        your <span>electric life.</span>
    </div>
    <div class="hero-sub">
        EV Buddy understands batteries, charging, faults and servicing.
        Ask anything about your electric vehicle and get intelligent,
        knowledge-grounded assistance.
    </div>
    """, unsafe_allow_html=True)

with hero_right:
    vehicle_display = (
        f"{vehicle_make} {vehicle_model}".strip()
        if vehicle_make or vehicle_model else "Your EV Profile"
    )

    st.markdown(f"""
    <div class="profile-card">
        <div class="profile-label">YOUR EV PROFILE</div>
        <div class="profile-name">🚗 {vehicle_display}</div>
        <div class="xp">● PROFILE ACTIVE</div>
        <div class="profile-desc">
            {country or "Set your region"}<br>
            {vehicle_year or "Add your model year"}<br><br>
            Configure your vehicle details to get
            more relevant EV assistance.
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.caption("Edit your vehicle profile from the sidebar.")


# --------------------------------------------------
# CHAT INPUT PANEL
# --------------------------------------------------

st.markdown("""
<div class="chat-panel">
    <div class="chat-heading">⚡ Ask EV Buddy</div>
    <div class="chat-caption">
        Your AI-powered EV companion — Ask, explore and learn.
    </div>
</div>
""", unsafe_allow_html=True)

with st.form("ev_chat_form", clear_on_submit=True):
    input_col, send_col = st.columns([8, 1])

    with input_col:
        question_input = st.text_input(
            "Your question",
            placeholder="e.g. My EV shows a battery warning after fast charging...",
            label_visibility="collapsed",
        )

    with send_col:
        submitted = st.form_submit_button(
            "➤",
            use_container_width=True,
        )

# --------------------------------------------------
# SUGGESTED QUESTIONS
# --------------------------------------------------

if submitted and question_input.strip():
    user_question = question_input.strip()
elif st.session_state.suggested_prompt:
    user_question = st.session_state.suggested_prompt
    st.session_state.suggested_prompt = None
else:
    user_question = None


# --------------------------------------------------
# PROCESS QUESTION
# --------------------------------------------------

if user_question:

    st.session_state.messages.append({
        "role": "user",
        "content": user_question,
    })

    try:
        with st.spinner("⚡ EV Buddy is thinking..."):
            answer = ask(
                agent,
                user_question,
                vehicle_context=vehicle_context,
            )

        st.session_state.messages.append({
            "role": "assistant",
            "content": answer,
        })

    except Exception:
        logger.exception("EV Buddy request failed")
        st.error("Something went wrong. Please try again.")

    st.rerun()


# --------------------------------------------------
# CHAT HISTORY
# --------------------------------------------------

if st.session_state.messages:

    st.markdown(
        '<div class="section-label">YOUR CONVERSATION</div>',
        unsafe_allow_html=True,
    )

    for message in st.session_state.messages:

        if message["role"] == "user":
            st.markdown(
                f'<div class="user-bubble">👤 {message["content"]}</div>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                '<div class="assistant-bubble">'
                '<b>⚡ EV Buddy</b></div>',
                unsafe_allow_html=True,
            )
            st.markdown(message["content"])


# --------------------------------------------------
# EV JOURNEY — FEATURE CARDS
# --------------------------------------------------

st.markdown("""
<div class="section-label">YOUR EV JOURNEY · 5 CAPABILITIES</div>
""", unsafe_allow_html=True)

features = [
    {
        "icon": "🔋",
        "step": "TOOL 01 · RANGE",
        "title": "Battery Range",
        "desc": "Estimate your EV's driving range based on battery capacity and energy consumption.",
        "prompt": "Calculate my EV driving range. What battery capacity and consumption details do you need?",
    },
    {
        "icon": "⚡",
        "step": "TOOL 02 · CHARGING",
        "title": "Charging Cost",
        "desc": "Estimate charging expenses using your electricity tariff and currency.",
        "prompt": "Help me calculate my EV charging cost. What information do you need?",
    },
    {
        "icon": "⏱️",
        "step": "TOOL 03 · TIME",
        "title": "Charging Time",
        "desc": "Estimate how long your EV will take to charge.",
        "prompt": "Estimate my EV charging time. What details do you need?",
    },
    {
        "icon": "🔧",
        "step": "TOOL 04 · DIAGNOSTICS",
        "title": "EV Troubleshooting",
        "desc": "Get initial safety-focused guidance for common EV issues and warning messages.",
        "prompt": "Help me troubleshoot an issue with my electric vehicle.",
    },
    {
        "icon": "📚",
        "step": "TOOL 05 · KNOWLEDGE",
        "title": "EV Knowledge",
        "desc": "Explore EV batteries, charging technology, maintenance and electric mobility.",
        "prompt": "Explain the latest EV battery technologies and how they work.",
    },
]

feature_cols = st.columns(5, gap="small")

for col, feature in zip(feature_cols, features):

    with col:
        st.markdown(f"""
        <div class="feature-card">
            <div class="feature-icon">{feature['icon']}</div>
            <div class="feature-step">{feature['step']}</div>
            <div class="feature-title">{feature['title']}</div>
            <div class="feature-desc">{feature['desc']}</div>
        </div>
        """, unsafe_allow_html=True)

        if st.button(
            "Explore →",
            key=f"feature_{feature['step']}",
            use_container_width=True,
        ):
            st.session_state.suggested_prompt = feature["prompt"]
            st.rerun()


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.markdown("---")

st.markdown("""
<div style="text-align:center; padding:15px; color:#8993a5;">
    <div style="font-size:19px; font-weight:800; color:#00e6a0;">
        ⚡ EV Buddy
    </div>
    <p style="font-size:11px;">
        Your Intelligent Electric Vehicle Companion
    </p>
    <p style="font-size:10px;">
        Powered by AI · Built for the Electric Future
    </p>
</div>
""", unsafe_allow_html=True)
