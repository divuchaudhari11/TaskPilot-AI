
import time

from google import genai
from google.genai import types

from config import GEMINI_API_KEY

from tools.calculator import calculate
from tools.task_manager import (
    add_task,
    get_tasks,
    complete_task
)
from tools.reminder_manager import (
    add_reminder,
    get_reminders
)
from tools.web_search import search_web
from tools.file_generator import generate_text_file

from tools.google_calendar import (
    create_calendar_event,
    get_calendar_events
)
from tools.gmail_manager import (
    search_gmail_messages,
    create_gmail_draft
)

from tools.tool_history import create_logged_tool


# ================= API CONFIGURATION =================

if not GEMINI_API_KEY:
    raise ValueError(
        "GEMINI_API_KEY is missing. Check your .env file."
    )

client = genai.Client(api_key=GEMINI_API_KEY)

MODEL_NAME = "gemini-3.5-flash-lite"

MAX_ATTEMPTS = 3
MAX_TOOL_CALLS = 10


# ================= SYSTEM INSTRUCTION =================

SYSTEM_INSTRUCTION = """
You are TaskPilot AI, an advanced intelligent productivity agent.

Your purpose is to understand user instructions, select suitable
tools and complete tasks accurately.

================ AVAILABLE TOOLS ================

CALCULATOR:
- calculate: Perform mathematical operations.
- Never guess mathematical results.

TASK MANAGEMENT:
- add_task: Create a task.
- get_tasks: View saved tasks.
- complete_task: Complete an existing task.

REMINDER MANAGEMENT:
- add_reminder: Create a reminder.
- get_reminders: View saved reminders.

WEB SEARCH:
- search_web: Search current information online.

FILE GENERATOR:
- generate_text_file: Create a text file when requested.

GOOGLE CALENDAR:
- create_calendar_event: Create a Google Calendar event.
- get_calendar_events: View upcoming Calendar events.
- Always provide timezone-aware start and end times.
- Never invent dates or times.
- If the user has not provided enough scheduling details,
  ask a follow-up question.

GMAIL:
- search_gmail_messages: Search Gmail using a query.
- create_gmail_draft: Create an email draft.
- Creating a draft does NOT send an email.
- Never claim an email was sent when only a draft was created.
- Ask for missing recipient, subject or message details.

================ EXECUTION RULES ================

1. Understand the complete user request before acting.

2. Use only tools relevant to the user's request.

3. You may execute multiple tools for one request.

4. Use tool results to decide the next action.

5. Never assume a tool succeeded without checking its result.

6. If Google account is not connected, explain that
   the user must connect Google first.

7. Never invent task IDs, reminder IDs, event details,
   Gmail messages or execution results.

8. For general questions, greetings and explanations,
   answer directly without unnecessary tool calls.

9. For ambiguous requests, ask a clarification question.

10. Do not repeat successful actions unnecessarily.

================ RESPONSE RULES ================

11. Clearly explain completed actions.

12. Keep responses concise and friendly.

13. Explain failures honestly.

14. Never claim an action was completed unless
    the corresponding tool confirms it.

15. Do not expose API keys, credentials or private
    configuration information.
"""


# ================= AVAILABLE TOOL FUNCTIONS =================

TOOL_FUNCTIONS = [
    calculate,
    add_task,
    get_tasks,
    complete_task,
    add_reminder,
    get_reminders,
    search_web,
    generate_text_file,
    create_calendar_event,
    get_calendar_events,
    search_gmail_messages,
    create_gmail_draft
]


# ================= ERROR DETECTION =================

def is_temporary_error(error: Exception) -> bool:
    """Identify temporary API or connection errors."""

    error_message = str(error).lower()

    temporary_errors = [
        "503",
        "500",
        "502",
        "504",
        "429",
        "resource_exhausted",
        "service_unavailable",
        "internal server error",
        "high demand",
        "temporarily unavailable",
        "timeout",
        "timed out",
        "connection reset",
        "connection error"
    ]

    return any(
        message in error_message
        for message in temporary_errors
    )


# ================= LOGGED TOOLS =================

def prepare_logged_tools(user_message: str):
    """Prepare tools with execution history tracking."""

    return [
        create_logged_tool(tool, user_message)
        for tool in TOOL_FUNCTIONS
    ]


# ================= ADVANCED AI AGENT =================

def run_agent(user_message: str) -> str:
    """
    Run TaskPilot AI with tool execution,
    multi-step reasoning and execution history.
    """

    user_message = user_message.strip()

    if not user_message:
        return "Please enter a message."

    for attempt in range(1, MAX_ATTEMPTS + 1):

        try:

            logged_tools = prepare_logged_tools(user_message)

            chat = client.chats.create(
                model=MODEL_NAME,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_INSTRUCTION,
                    tools=logged_tools,
                    temperature=0.3,
                    automatic_function_calling=(
                        types.AutomaticFunctionCallingConfig(
                            maximum_remote_calls=MAX_TOOL_CALLS
                        )
                    )
                )
            )

            response = chat.send_message(user_message)

            if response.text:
                return response.text

            return (
                "I processed your request, but no text response "
                "was generated. Please try again."
            )

        except Exception as error:

            if (
                is_temporary_error(error)
                and attempt < MAX_ATTEMPTS
            ):

                wait_time = 2 ** attempt

                print(
                    f"Temporary API error. "
                    f"Retrying in {wait_time} seconds. "
                    f"Attempt {attempt}/{MAX_ATTEMPTS}"
                )

                time.sleep(wait_time)

            else:

                return f"Agent Error: {error}"

    return "Agent Error: Maximum retry attempts reached."
