from __future__ import annotations

import random
from datetime import datetime
from typing import Any

import pandas as pd
import streamlit as st
from gtts import gTTS

from data import get_demo_ponds
from parser import missing_message_telugu, parse_pond_message
from risk import assess_risk


st.set_page_config(
    page_title="AquaGuard Bot",
    page_icon="🦐",
    layout="wide",
    initial_sidebar_state="expanded",
)


st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+Telugu:wght@400;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Noto Sans Telugu', sans-serif;
    }

    .main {
        background: #f5fbf8;
    }

    .hero {
        background: linear-gradient(135deg, #00695c, #0288d1);
        padding: 28px;
        border-radius: 20px;
        color: white;
        margin-bottom: 20px;
    }

    .hero h1 {
        font-size: 38px;
        margin-bottom: 5px;
    }

    .hero p {
        font-size: 17px;
        margin: 0;
    }

    .info-card {
        background: white;
        padding: 18px;
        border-radius: 15px;
        border: 1px solid #d9eee7;
        box-shadow: 0 3px 12px rgba(0,0,0,0.05);
        margin-bottom: 15px;
    }

    .risk-high {
        background: #ffebee;
        border-left: 7px solid #d32f2f;
        padding: 18px;
        border-radius: 12px;
    }

    .risk-medium {
        background: #fff8e1;
        border-left: 7px solid #f9a825;
        padding: 18px;
        border-radius: 12px;
    }

    .risk-low {
        background: #e8f5e9;
        border-left: 7px solid #2e7d32;
        padding: 18px;
        border-radius: 12px;
    }

    .disclaimer {
        background: #fff8e1;
        border: 1px solid #ffe082;
        padding: 12px;
        border-radius: 10px;
        font-size: 13px;
    }

    .metric-card {
        background: white;
        padding: 18px;
        border-radius: 15px;
        text-align: center;
        border: 1px solid #d9eee7;
    }

    .metric-number {
        font-size: 30px;
        font-weight: 700;
        color: #00695c;
    }

    .metric-label {
        font-size: 14px;
        color: #666;
    }

    .telugu-text {
        font-size: 18px;
        line-height: 1.8;
    }

    .stButton > button {
        border-radius: 10px;
        font-weight: 600;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


if "messages" not in st.session_state:
    st.session_state.messages = []

if "history" not in st.session_state:
    st.session_state.history = []

if "simulated_ponds" not in st.session_state:
    st.session_state.simulated_ponds = []

if "demo_message" not in st.session_state:
    st.session_state.demo_message = ""

if "language" not in st.session_state:
    st.session_state.language = "తెలుగు"


def speak_telugu(text: str) -> bytes | None:
    try:
        tts = gTTS(text=text, lang="te", slow=False)
        audio_path = "aquaguard_response.mp3"
        tts.save(audio_path)

        with open(audio_path, "rb") as audio_file:
            return audio_file.read()

    except Exception:
        return None


def transcribe_audio(audio_file: Any) -> str | None:
    try:
        import speech_recognition as sr

        recognizer = sr.Recognizer()

        with sr.AudioFile(audio_file) as source:
            audio = recognizer.record(source)

        return recognizer.recognize_google(
            audio,
            language="te-IN",
        )

    except Exception:
        return None


def add_history(
    reading: dict[str, Any],
    result: dict[str, Any],
) -> None:

    st.session_state.history.append(
        {
            "time": datetime.now().strftime("%H:%M:%S"),
            "pH": reading.get("ph"),
            "Salinity": reading.get("salinity"),
            "Temperature": reading.get("temperature"),
            "DO": reading.get("do"),
            "Risk": result.get("risk_level"),
            "Score": result.get("score"),
        }
    )


def create_simulated_reading() -> dict[str, Any]:

    return {
        "ph": round(random.uniform(7.2, 8.8), 1),
        "salinity": round(random.uniform(8, 27), 1),
        "temperature": round(random.uniform(28, 35), 1),
        "do": round(random.uniform(2.8, 6.2), 1),
        "observations": random.choice(
            [
                [],
                ["green"],
                ["brown"],
                ["foul smell"],
                ["shrimp swimming at surface"],
            ]
        ),
    }


def simulate_readings() -> None:

    villages = [
        "Mypadu",
        "Kodur",
        "Kovur",
        "Gudur",
        "Vakadu",
    ]

    new_ponds = []

    for index in range(5):

        reading = create_simulated_reading()
        result = assess_risk(reading)

        new_ponds.append(
            {
                "owner": f"Demo Farmer {index + 1}",
                "village": villages[index],
                "risk": result["risk_level"],
                "last_reading": (
                    f"pH {reading['ph']} | "
                    f"DO {reading['do']}"
                ),
            }
        )

    st.session_state.simulated_ponds.extend(new_ponds)


def risk_box(result: dict[str, Any]) -> None:

    level = result["risk_level"]

    if level == "High":
        css_class = "risk-high"
        emoji = "🔴"

    elif level == "Medium":
        css_class = "risk-medium"
        emoji = "🟠"

    else:
        css_class = "risk-low"
        emoji = "🟢"

    st.markdown(
        f"""
        <div class="{css_class}">
            <h3>{emoji} Risk: {level}</h3>
            <p><b>Risk Score:</b> {result['score']}/100</p>
            <p><b>Reason:</b> {result['reason_text']}</p>
            <p><b>Action:</b> {result['advice']}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def process_message(message: str) -> None:

    message = message.strip()

    if not message:
        return

    st.session_state.messages.append(
        {
            "role": "user",
            "content": message,
        }
    )

    reading = parse_pond_message(message)

    if not reading["complete"]:

        response = missing_message_telugu(
            reading["missing"]
        )

        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": response,
            }
        )

        return

    result = assess_risk(reading)

    response = (
        f"రిస్క్ స్థాయి: {result['risk_level']}\n\n"
        f"స్కోర్: {result['score']}/100\n\n"
        f"కారణం: {result['reason_text']}\n\n"
        f"చర్య: {result['advice']}"
    )

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": response,
            "result": result,
        }
    )

    add_history(reading, result)


def render_chat() -> None:

    st.subheader("🦐 AquaGuard Chat")

    st.write(
        "మీ చెరువు నీటి వివరాలను తెలుగులో లేదా English లో పంపండి."
    )

    if not st.session_state.messages:

        st.info(
            "ఉదాహరణ: pH 7.8, salinity 15, temperature 31, "
            "DO 3.5, water looks green"
        )

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):

            st.markdown(message["content"])

            if (
                message["role"] == "assistant"
                and "result" in message
            ):

                result = message["result"]

                risk_box(result)

                audio = speak_telugu(
                    result["advice"]
                )

                if audio:

                    st.audio(
                        audio,
                        format="audio/mp3",
                    )

                else:

                    st.warning(
                        "Voice response unavailable. "
                        "Internet connection is required for Telugu TTS."
                    )

    typed_message = st.chat_input(
        "చెరువు వివరాలు టైప్ చేయండి..."
    )

    if typed_message:

        process_message(typed_message)
        st.rerun()

    st.divider()

    st.markdown("### 🎙️ Voice Input")

    audio_input = None

    if hasattr(st, "audio_input"):

        audio_input = st.audio_input(
            "తెలుగులో మాట్లాడండి"
        )

    uploaded_audio = st.file_uploader(
        "లేదా audio file upload చేయండి",
        type=["wav", "aiff", "aif", "flac"],
    )

    selected_audio = audio_input or uploaded_audio

    if selected_audio:

        st.audio(selected_audio)

        if st.button(
            "🎤 Convert Voice to Text",
            use_container_width=True,
        ):

            text = transcribe_audio(
                selected_audio
            )

            if text:

                st.success(
                    f"Recognized: {text}"
                )

                process_message(text)

                st.rerun()

            else:

                st.warning(
                    "Voice recognition failed. "
                    "దయచేసి క్రింద Text Input ఉపయోగించండి."
                )


def render_dashboard() -> None:

    st.subheader("📊 Pond Risk Dashboard")

    demo_data = get_demo_ponds()

    simulated_data = pd.DataFrame(
        st.session_state.simulated_ponds
    )

    history_data = pd.DataFrame(
        st.session_state.history
    )

    columns = [
        "owner",
        "village",
        "risk",
        "last_reading",
    ]

    frames = [demo_data[columns]]

    if not simulated_data.empty:
        frames.append(
            simulated_data[columns]
        )

    dashboard_data = pd.concat(
        frames,
        ignore_index=True,
    )

    if not history_data.empty:

        history_rows = pd.DataFrame(
            [
                {
                    "owner": "Current User",
                    "village": "My Pond",
                    "risk": row.get("Risk"),
                    "last_reading": (
                        f"pH {row.get('pH')} | "
                        f"DO {row.get('DO')}"
                    ),
                }
                for _, row in history_data.iterrows()
            ]
        )

        dashboard_data = pd.concat(
            [
                dashboard_data,
                history_rows,
            ],
            ignore_index=True,
        )

    total = len(dashboard_data)
    high = int(
        (dashboard_data["risk"] == "High").sum()
    )
    medium = int(
        (dashboard_data["risk"] == "Medium").sum()
    )
    low = int(
        (dashboard_data["risk"] == "Low").sum()
    )

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-number">{total}</div>
                <div class="metric-label">Total Ponds</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with c2:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-number">{low}</div>
                <div class="metric-label">Low Risk</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with c3:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-number">{medium}</div>
                <div class="metric-label">Medium Risk</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with c4:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-number">{high}</div>
                <div class="metric-label">High Risk</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.write("")

    if st.button(
        "🔄 Simulate 5 New Readings",
        use_container_width=True,
    ):

        simulate_readings()
        st.rerun()

    st.markdown("### Pond Monitoring")

    st.dataframe(
        dashboard_data,
        use_container_width=True,
        hide_index=True,
    )

    chart_data = pd.DataFrame(
        {
            "Risk Level": [
                "Low",
                "Medium",
                "High",
            ],
            "Number of Ponds": [
                low,
                medium,
                high,
            ],
        }
    )

    st.markdown("### Risk Distribution")

    st.bar_chart(
        chart_data.set_index("Risk Level")
    )


def render_sidebar() -> None:

    with st.sidebar:

        st.markdown(
            """
            <h2>🦐 AquaGuard Bot</h2>
            <p>Early Warning Assistant for Shrimp Farmers</p>
            """,
            unsafe_allow_html=True,
        )

        st.divider()

        st.session_state.language = st.radio(
            "Language",
            [
                "తెలుగు",
                "English",
            ],
        )

        st.divider()

        st.markdown("### 🧪 Demo Mode")

        if st.button(
            "Fill Demo Message",
            use_container_width=True,
        ):

            st.session_state.demo_message = (
                "pH 7.8, salinity 15, temperature 31, "
                "DO 3.5, water looks green"
            )

            st.session_state.messages.append(
                {
                    "role": "user",
                    "content": st.session_state.demo_message,
                }
            )

            reading = parse_pond_message(
                st.session_state.demo_message
            )

            result = assess_risk(reading)

            response = (
                f"రిస్క్ స్థాయి: {result['risk_level']}\n\n"
                f"స్కోర్: {result['score']}/100\n\n"
                f"కారణం: {result['reason_text']}\n\n"
                f"చర్య: {result['advice']}"
            )

            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "content": response,
                    "result": result,
                }
            )

            add_history(
                reading,
                result,
            )

            st.rerun()

        st.markdown(
            """
            <div class="disclaimer">
            ⚠️ <b>Prototype</b><br>
            Model trained on synthetic data;
            needs calibration with real pond data.
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.write("")

        if st.button(
            "🗑️ Clear Chat",
            use_container_width=True,
        ):

            st.session_state.messages = []
            st.session_state.history = []
            st.rerun()


render_sidebar()

st.markdown(
    """
    <div class="hero">
        <h1>🦐 AquaGuard Bot</h1>
        <p>
        Telugu Voice-First Early Warning Assistant
        for Shrimp Farmers
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

tab_chat, tab_dashboard = st.tabs(
    [
        "💬 Chat",
        "📊 Dashboard",
    ]
)

with tab_chat:
    render_chat()

with tab_dashboard:
    render_dashboard()