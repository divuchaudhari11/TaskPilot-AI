
import os
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

# Read API key from Streamlit Secrets or local .env
try:
    GEMINI_API_KEY = st.secrets.get(
        "GEMINI_API_KEY",
        os.getenv("GEMINI_API_KEY")
    )
except Exception:
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

APP_NAME = "TaskPilot AI"

APP_TAGLINE = "Your intelligent assistant that plans, manages and executes tasks."

DATABASE_PATH = "database/taskpilot.db"
