from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier

from data import FEATURES, generate_synthetic_training_data


ADVICE_TEMPLATES: dict[str, str] = {
    "low_do": "ఈ రాత్రి ఏరేటర్లు పెంచండి.",
    "high_temperature": "నీటి ఉష్ణోగ్రతను గమనించి ఏరేషన్ పెంచండి.",
    "low_ph": "pH తక్కువగా ఉంది. వెంటనే నీటి pH ను మళ్లీ పరీక్షించండి.",
    "high_ph": "pH ఎక్కువగా ఉంది. నీటి నాణ్యతను మళ్లీ పరీక్షించండి.",
    "low_salinity": "లవణీయత తక్కువగా ఉంది. నీటిని మళ్లీ పరీక్షించి నిపుణుడిని సంప్రదించండి.",
    "high_salinity": "లవణీయత ఎక్కువగా ఉంది. నీటి మార్పులు నెమ్మదిగా నిర్వహించండి.",
    "foul_smell": "దుర్వాసన ఉంది. ఏరేషన్ పెంచి నీటి నాణ్యతను వెంటనే పరీక్షించండి.",
    "surface_swimming": "రొయ్యలు పైకి వస్తున్నాయి. ఏరేషన్ పెంచి DO వెంటనే పరీక్షించండి.",
    "brown_water": "నీరు గోధుమగా ఉంది. నీటి నాణ్యతను పరీక్షించి ఏరేషన్ పరిశీలించండి.",
    "green_water": "నీరు ఆకుపచ్చగా ఉంది. రాత్రి ఏరేషన్‌ను గమనించండి.",
    "ml_risk": "నీటి పారామీటర్లను మళ్లీ పరీక్షించి ఏరేషన్‌ను గమనించండి.",
    "normal": "నీటి పరిస్థితులు ప్రస్తుతం సాధారణంగా ఉన్నాయి. రోజువారీ పరీక్ష కొనసాగించండి.",
}


def train_model() -> RandomForestClassifier:
    """Train a small RandomForest on synthetic data."""

    training_data = generate_synthetic_training_data()

    model = RandomForestClassifier(
        n_estimators=80,
        max_depth=7,
        random_state=42,
        class_weight="balanced",
    )

    model.fit(training_data[FEATURES], training_data["risk"])

    return model


MODEL = train_model()


def critical_alerts(reading: dict[str, Any]) -> list[dict[str, Any]]:
    """Apply always-on safety rules."""

    alerts: list[dict[str, Any]] = []

    ph = reading.get("ph")
    salinity = reading.get("salinity")
    temperature = reading.get("temperature")
    dissolved_oxygen = reading.get("do")

    if dissolved_oxygen is not None and dissolved_oxygen < 4:
        alerts.append(
            {
                "reason": "low_do",
                "message": f"DO చాలా తక్కువగా ఉంది ({dissolved_oxygen:.1f} mg/L).",
                "severity": 100,
            }
        )

    if ph is not None and ph < 7.5:
        alerts.append(
            {
                "reason": "low_ph",
                "message": f"pH తక్కువగా ఉంది ({ph:.1f}).",
                "severity": 85,
            }
        )

    if ph is not None and ph > 8.5:
        alerts.append(
            {
                "reason": "high_ph",
                "message": f"pH ఎక్కువగా ఉంది ({ph:.1f}).",
                "severity": 85,
            }
        )

    if temperature is not None and temperature > 33:
        alerts.append(
            {
                "reason": "high_temperature",
                "message": f"ఉష్ణోగ్రత ఎక్కువగా ఉంది ({temperature:.1f} °C).",
                "severity": 80,
            }
        )

    if salinity is not None and salinity < 10:
        alerts.append(
            {
                "reason": "low_salinity",
                "message": f"లవణీయత తక్కువగా ఉంది ({salinity:.1f} ppt).",
                "severity": 75,
            }
        )

    if salinity is not None and salinity > 25:
        alerts.append(
            {
                "reason": "high_salinity",
                "message": f"లవణీయత ఎక్కువగా ఉంది ({salinity:.1f} ppt).",
                "severity": 75,
            }
        )

    return alerts


def _feature_row(reading: dict[str, Any]) -> pd.DataFrame:
    observations = reading.get("observations", [])

    return pd.DataFrame(
        [
            {
                "ph": reading.get("ph", 8.0),
                "salinity": reading.get("salinity", 17.0),
                "temperature": reading.get("temperature", 30.0),
                "do": reading.get("do", 5.0),
                "green_water": int("green" in observations),
                "brown_water": int("brown" in observations),
                "foul_smell": int("foul smell" in observations),
                "surface_swimming": int(
                    "shrimp swimming at surface" in observations
                ),
            }
        ]
    )[FEATURES]


def assess_risk(reading: dict[str, Any]) -> dict[str, Any]:
    """Combine critical rules and synthetic ML prediction."""

    alerts = critical_alerts(reading)

    row = _feature_row(reading)

    probabilities = MODEL.predict_proba(row)[0]
    classes = MODEL.classes_

    probability_map = dict(zip(classes, probabilities))

    ml_risk = str(MODEL.predict(row)[0])

    ml_score = (
        probability_map.get("Low", 0) * 15
        + probability_map.get("Medium", 0) * 50
        + probability_map.get("High", 0) * 90
    )

    score = float(ml_score)

    if alerts:
        score = max(score, max(alert["severity"] for alert in alerts))

    observations = reading.get("observations", [])

    if "foul smell" in observations:
        score = max(score, 75)

    if "shrimp swimming at surface" in observations:
        score = max(score, 70)

    if score >= 60:
        risk_level = "High"
    elif score >= 30:
        risk_level = "Medium"
    else:
        risk_level = "Low"

    if alerts:
        top_alert = max(alerts, key=lambda item: item["severity"])
        reason = top_alert["reason"]
        reason_text = top_alert["message"]
    elif "foul smell" in observations:
        reason = "foul_smell"
        reason_text = "నీటిలో దుర్వాసన కనిపించింది."
    elif "shrimp swimming at surface" in observations:
        reason = "surface_swimming"
        reason_text = "రొయ్యలు నీటి పైభాగంలో ఈదుతున్నాయి."
    elif "brown" in observations:
        reason = "brown_water"
        reason_text = "నీరు గోధుమ రంగులో కనిపిస్తోంది."
    elif "green" in observations:
        reason = "green_water"
        reason_text = "నీరు ఆకుపచ్చగా కనిపిస్తోంది."
    elif risk_level != "Low":
        reason = "ml_risk"
        reason_text = f"సింథటిక్ ML మోడల్ {ml_risk} రిస్క్‌ను సూచించింది."
    else:
        reason = "normal"
        reason_text = "ప్రధాన ప్రమాద సూచన కనిపించలేదు."

    return {
        "risk_level": risk_level,
        "score": round(min(score, 100), 1),
        "reason": reason,
        "reason_text": reason_text,
        "advice": ADVICE_TEMPLATES.get(reason, ADVICE_TEMPLATES["ml_risk"]),
        "critical_alerts": alerts,
        "ml_prediction": ml_risk,
        "model_data_source": "SYNTHETIC",
    }