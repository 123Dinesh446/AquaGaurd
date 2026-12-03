from __future__ import annotations

from typing import Final

import numpy as np
import pandas as pd


FEATURES: Final[list[str]] = [
    "ph",
    "salinity",
    "temperature",
    "do",
    "green_water",
    "brown_water",
    "foul_smell",
    "surface_swimming",
]


def generate_synthetic_training_data(
    n_samples: int = 1000,
    random_state: int = 42,
) -> pd.DataFrame:
    """Generate clearly labeled synthetic pond data for the demo."""

    rng = np.random.default_rng(random_state)

    ph = rng.uniform(6.8, 9.2, n_samples)
    salinity = rng.uniform(5, 30, n_samples)
    temperature = rng.uniform(26, 36, n_samples)
    dissolved_oxygen = rng.uniform(2, 7, n_samples)

    green_water = rng.binomial(1, 0.25, n_samples)
    brown_water = rng.binomial(1, 0.12, n_samples)
    foul_smell = rng.binomial(1, 0.08, n_samples)
    surface_swimming = rng.binomial(1, 0.10, n_samples)

    risk_score = (
        np.maximum(0, 4 - dissolved_oxygen) * 22
        + np.maximum(0, 7.5 - ph) * 12
        + np.maximum(0, ph - 8.5) * 12
        + np.maximum(0, temperature - 33) * 10
        + np.maximum(0, 10 - salinity) * 2
        + np.maximum(0, salinity - 25) * 2
        + green_water * 8
        + brown_water * 12
        + foul_smell * 20
        + surface_swimming * 18
        + rng.normal(0, 4, n_samples)
    )

    risk_score = np.clip(risk_score, 0, 100)

    risk = np.where(
        risk_score >= 60,
        "High",
        np.where(risk_score >= 30, "Medium", "Low"),
    )

    return pd.DataFrame(
        {
            "ph": ph,
            "salinity": salinity,
            "temperature": temperature,
            "do": dissolved_oxygen,
            "green_water": green_water,
            "brown_water": brown_water,
            "foul_smell": foul_smell,
            "surface_swimming": surface_swimming,
            "risk": risk,
            "data_source": "SYNTHETIC",
        }
    )


def get_demo_ponds() -> pd.DataFrame:
    """Return seeded demo ponds for the dashboard."""

    return pd.DataFrame(
        [
            {
                "owner": "Ramesh",
                "village": "Mypadu",
                "risk": "Low",
                "last_reading": "pH 8.0 | DO 5.6",
            },
            {
                "owner": "Suresh",
                "village": "Kodur",
                "risk": "Medium",
                "last_reading": "pH 7.4 | DO 4.2",
            },
            {
                "owner": "Lakshmi",
                "village": "Nellore",
                "risk": "High",
                "last_reading": "pH 7.2 | DO 2.9",
            },
            {
                "owner": "Ravi",
                "village": "Kovur",
                "risk": "Low",
                "last_reading": "pH 8.1 | DO 5.8",
            },
            {
                "owner": "Prasad",
                "village": "Tada",
                "risk": "Medium",
                "last_reading": "pH 8.6 | DO 4.1",
            },
            {
                "owner": "Anitha",
                "village": "Gudur",
                "risk": "High",
                "last_reading": "pH 7.6 | DO 3.1",
            },
            {
                "owner": "Venkat",
                "village": "Vakadu",
                "risk": "Low",
                "last_reading": "pH 8.0 | DO 5.2",
            },
            {
                "owner": "Kiran",
                "village": "Sullurpeta",
                "risk": "Medium",
                "last_reading": "pH 8.7 | DO 4.5",
            },
        ]
    )