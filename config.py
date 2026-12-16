

import os
import streamlit as st
from dotenv import load_dotenv

load_dotenv()


def get_config_value(key):
    """Read configuration from Streamlit Secrets or local .env."""
    try:
        return st.secrets.get(key, os.getenv(key))
    except Exception:
        return os.getenv(key)


# Gemini API
GEMINI_API_KEY = get_config_value("GEMINI_API_KEY")

# Google OAuth
GOOGLE_CLIENT_ID = get_config_value("GOOGLE_CLIENT_ID")
GOOGLE_CLIENT_SECRET = get_config_value("GOOGLE_CLIENT_SECRET")

# Application
APP_NAME = "TaskPilot AI"

APP_TAGLINE = (
    "Your intelligent assistant that plans, manages and executes tasks."
)

DATABASE_PATH = "database/taskpilot.db"
