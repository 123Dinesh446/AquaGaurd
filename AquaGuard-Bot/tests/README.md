# 🦐 AquaGuard Bot

A Telugu, voice-first early-warning assistant for shrimp farmers.

## Features

- Telugu/English text input
- Telugu voice input
- Speech-to-text using SpeechRecognition
- Telugu text-to-speech using gTTS
- Pond parameter extraction
- pH monitoring
- Salinity monitoring
- Temperature monitoring
- Dissolved Oxygen monitoring
- Water observation detection
- Rule-based critical alerts
- Synthetic RandomForest risk model
- Low / Medium / High risk levels
- 0-100 risk score
- Telugu recommendations
- Pond dashboard
- Demo simulation mode

## Tech Stack

- Python 3.10+
- Streamlit
- Pandas
- NumPy
- Scikit-learn
- SpeechRecognition
- gTTS

## Important

The machine-learning model is trained on synthetic data for prototype demonstration.

Prototype. Model trained on synthetic data; needs calibration with real pond data.

The real dataset can later replace the synthetic generator in `data.py`.

## Setup

Create a virtual environment:

```bash
python -m venv .venv