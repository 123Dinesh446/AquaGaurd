import re
from typing import Any

TELUGU_DIGITS = str.maketrans(
    "౦౧౨౩౪౫౬౭౮౯",
    "0123456789"
)


def normalize_digits(text: str) -> str:
    return text.translate(TELUGU_DIGITS)


def extract_number(text: str, patterns: list[str]) -> float | None:
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            try:
                return float(match.group(1))
            except (ValueError, IndexError):
                continue
    return None


def detect_observations(text: str) -> list[str]:
    text_lower = text.lower()

    keywords = {
        "green": [
            "green",
            "green water",
            "నీరు ఆకుపచ్చ",
            "నీరు పచ్చగా",
            "ఆకుపచ్చ నీరు",
            "పచ్చ నీరు",
        ],
        "brown": [
            "brown",
            "brown water",
            "నీరు గోధుమ",
            "నీరు గోధుమగా",
            "గోధుమ రంగు",
        ],
        "foul smell": [
            "foul smell",
            "bad smell",
            "smelly",
            "దుర్వాసన",
            "చెడు వాసన",
        ],
        "shrimp swimming at surface": [
            "shrimp swimming at surface",
            "shrimp at surface",
            "shrimp coming to surface",
            "shrimp swimming on surface",
            "రొయ్యలు పైకి వస్తున్నాయి",
            "రొయ్యలు నీటి పైకి",
            "రొయ్యలు పైకి",
        ],
    }

    observations = []

    for observation, words in keywords.items():
        if any(word.lower() in text_lower for word in words):
            observations.append(observation)

    return observations


def parse_pond_message(message: str) -> dict[str, Any]:
    text = normalize_digits(message)

    ph = extract_number(
        text,
        [
            r"\bpH\s*[:=]?\s*(\d+(?:\.\d+)?)",
            r"\bph\s*(?:is|at)?\s*(\d+(?:\.\d+)?)",
            r"పీహెచ్\s*[:=]?\s*(\d+(?:\.\d+)?)",
        ],
    )

    salinity = extract_number(
        text,
        [
            r"salinity\s*[:=]?\s*(\d+(?:\.\d+)?)",
            r"salinity\s*(?:is|at)?\s*(\d+(?:\.\d+)?)",
            r"లవణీయత\s*[:=]?\s*(\d+(?:\.\d+)?)",
            r"సాలినిటీ\s*[:=]?\s*(\d+(?:\.\d+)?)",
        ],
    )

    temperature = extract_number(
        text,
        [
            r"temperature\s*[:=]?\s*(\d+(?:\.\d+)?)",
            r"temp\s*[:=]?\s*(\d+(?:\.\d+)?)",
            r"temperature\s*(?:is|at)?\s*(\d+(?:\.\d+)?)",
            r"ఉష్ణోగ్రత\s*[:=]?\s*(\d+(?:\.\d+)?)",
            r"టెంపరేచర్\s*[:=]?\s*(\d+(?:\.\d+)?)",
        ],
    )

    dissolved_oxygen = extract_number(
        text,
        [
            r"\bDO\s*[:=]?\s*(\d+(?:\.\d+)?)",
            r"\bdo\s*(?:is|at)?\s*(\d+(?:\.\d+)?)",
            r"dissolved oxygen\s*[:=]?\s*(\d+(?:\.\d+)?)",
            r"డీఓ\s*[:=]?\s*(\d+(?:\.\d+)?)",
            r"కరిగిన ఆక్సిజన్\s*[:=]?\s*(\d+(?:\.\d+)?)",
        ],
    )

    observations = detect_observations(text)

    missing = []

    if ph is None:
        missing.append("pH")

    if salinity is None:
        missing.append("salinity")

    if temperature is None:
        missing.append("temperature")

    if dissolved_oxygen is None:
        missing.append("DO")

    return {
        "ph": ph,
        "salinity": salinity,
        "temperature": temperature,
        "do": dissolved_oxygen,
        "observations": observations,
        "missing": missing,
        "complete": len(missing) == 0,
    }


def missing_message_telugu(missing: list[str]) -> str:
    names = {
        "pH": "pH",
        "salinity": "లవణీయత",
        "temperature": "ఉష్ణోగ్రత",
        "DO": "DO",
    }

    if not missing:
        return ""

    if len(missing) == 1:
        return f"దయచేసి {names[missing[0]]} విలువను కూడా చెప్పండి."

    values = ", ".join(names[item] for item in missing)

    return f"దయచేసి {values} విలువలను కూడా చెప్పండి."