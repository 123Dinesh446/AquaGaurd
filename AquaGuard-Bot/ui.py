import streamlit as st


def risk_badge(risk: str) -> str:
    risk = risk.lower()

    if risk == "high":
        return "🔴 HIGH"

    if risk == "medium":
        return "🟠 MEDIUM"

    return "🟢 LOW"


def render_metric_card(title, value, subtitle=""):
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-title">{title}</div>
            <div class="metric-value">{value}</div>
            <div class="metric-subtitle">{subtitle}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def render_risk_card(
    risk,
    score,
    reason,
    advice,
    language="English"
):
    badge = risk_badge(risk)

    if language == "తెలుగు":
        title = "చెరువు ప్రమాద స్థాయి"
        score_text = "ప్రమాద స్కోర్"
        why = "ఎందుకు?"
        action = "ఏం చేయాలి?"
    else:
        title = "Pond Risk Level"
        score_text = "Risk Score"
        why = "Why?"
        action = "What to do?"

    st.markdown(
        f"""
        <div class="risk-card">
            <h2>{title}</h2>
            <div class="risk-badge">{badge}</div>

            <h4>{score_text}: {score}/100</h4>

            <hr>

            <h4>{why}</h4>
            <p>{reason}</p>

            <h4>{action}</h4>
            <p>{advice}</p>
        </div>
        """,
        unsafe_allow_html=True
    )


def render_source_card(
    sources,
    language="English"
):
    if not sources:
        return

    title = (
        "జ్ఞాన వనరులు"
        if language == "తెలుగు"
        else "Knowledge Sources"
    )

    st.markdown(f"### 📚 {title}")

    for source in sources:
        st.caption(
            f"📄 {source['file']} "
            f"• relevance: {source['score']}"
        )