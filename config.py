
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Gemini API Key
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Application Settings
APP_NAME = "TaskPilot AI"
APP_TAGLINE = "Your intelligent assistant that plans, manages and executes tasks."

# Database Settings
DATABASE_PATH = "database/taskpilot.db"
