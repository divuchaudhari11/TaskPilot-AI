
import streamlit as st

from config import APP_NAME, APP_TAGLINE
from database.db import initialize_database
from tools.ai_agent import run_agent
from tools.task_manager import get_tasks, complete_task
from tools.reminder_manager import get_reminders
from tools.reminder_scheduler import (
    start_scheduler,
    get_unread_notifications,
    mark_notification_read
)
from tools.tool_history import (
    get_tool_history,
    get_tool_analytics
)
from tools.google_integration import (
    handle_google_callback,
    show_google_integration_page
)


# ================= PAGE CONFIGURATION =================

st.set_page_config(
    page_title=APP_NAME,
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ================= INITIALIZATION =================

initialize_database()
start_scheduler()

if "page" not in st.session_state:
    st.session_state.page = "Dashboard"

if "messages" not in st.session_state:
    st.session_state.messages = []

# Process Google OAuth redirect.
handle_google_callback()


# ================= LOAD DATA =================

tasks = get_tasks()
reminders = get_reminders()
tool_history = get_tool_history(limit=100)
analytics = get_tool_analytics()

pending_tasks = [
    task for task in tasks
    if str(task.get("status", "")).lower() == "pending"
]

completed_tasks = [
    task for task in tasks
    if str(task.get("status", "")).lower() == "completed"
]

total_tasks = len(tasks)
total_reminders = len(reminders)

completion_rate = (
    len(completed_tasks) / total_tasks * 100
    if total_tasks > 0 else 0
)

successful_executions = [
    item for item in tool_history
    if item.get("status") == "Success"
]

failed_executions = [
    item for item in tool_history
    if item.get("status") == "Failed"
]


# ================= CUSTOM CSS =================

st.markdown("""
<style>

.stApp {
    background:
        radial-gradient(
            circle at top right,
            rgba(75, 85, 180, 0.15),
            transparent 35%
        ),
        #0E1117;
    color: #F1F3F9;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
}

[data-testid="stSidebar"] {
    background: #111827;
    border-right: 1px solid rgba(124, 131, 253, 0.2);
}

.brand-box {
    background: linear-gradient(135deg, #252C50, #171D35);
    padding: 22px 15px;
    border-radius: 16px;
    text-align: center;
    border: 1px solid rgba(124, 131, 253, 0.25);
    margin-bottom: 25px;
}

.brand-symbol {
    font-size: 38px;
    margin-bottom: 5px;
}

.brand-title {
    font-size: 24px;
    font-weight: 800;
    color: #FFFFFF;
}

.brand-subtitle {
    font-size: 10px;
    letter-spacing: 2px;
    color: #A5ACFF;
    margin-top: 5px;
}

.hero {
    background: linear-gradient(120deg, #20294B, #30366B);
    border: 1px solid rgba(124, 131, 253, 0.3);
    border-radius: 20px;
    padding: 35px;
    margin-bottom: 25px;
}

.hero-logo {
    font-size: 38px;
}

.hero-label {
    color: #B6BCFF;
    font-size: 11px;
    letter-spacing: 2px;
    margin-top: 12px;
}

.hero h1 {
    color: white;
    font-size: 34px;
    margin-bottom: 8px;
}

.hero p {
    color: #D4D8F5;
    font-size: 15px;
}

.metric-card {
    background: #1B2230;
    border: 1px solid #303B55;
    border-radius: 15px;
    padding: 20px;
    min-height: 125px;
}

.metric-label {
    color: #A9B1C5;
    font-size: 13px;
}

.metric-value {
    font-size: 30px;
    font-weight: 800;
    color: #FFFFFF;
    margin-top: 8px;
}

.metric-icon {
    font-size: 23px;
    margin-bottom: 8px;
}

.section-card {
    background: #1B2230;
    border: 1px solid #303B55;
    border-radius: 15px;
    padding: 20px;
    margin-bottom: 15px;
}

.feature-card {
    background: #1B2230;
    border: 1px solid #303B55;
    border-radius: 15px;
    padding: 20px;
    min-height: 145px;
}

.feature-icon {
    font-size: 27px;
    margin-bottom: 10px;
}

.feature-title {
    font-weight: 700;
    font-size: 17px;
    color: white;
}

.feature-description {
    color: #A9B1C5;
    font-size: 13px;
    margin-top: 8px;
}

.stButton > button {
    border-radius: 9px;
    border: 1px solid #555FC0;
    background: #30366B;
    color: white;
    font-weight: 600;
}

.stButton > button:hover {
    background: #454DA0;
    border-color: #7C83FD;
    color: white;
}

.stTextInput input,
.stTextArea textarea {
    background: #171D2A;
    color: white;
    border: 1px solid #39445C;
}

div[data-testid="stMetric"] {
    background: #1B2230;
    border: 1px solid #303B55;
    padding: 15px;
    border-radius: 13px;
}

hr {
    border-color: #303B55;
}

</style>
""", unsafe_allow_html=True)


# ================= SIDEBAR =================

with st.sidebar:

    st.markdown("""
    <div class="brand-box">
        <div class="brand-symbol">🧭</div>
        <div class="brand-title">TaskPilot AI</div>
        <div class="brand-subtitle">SMART PRODUCTIVITY HUB</div>
    </div>
    """, unsafe_allow_html=True)

    st.caption("WORKSPACE NAVIGATION")

    navigation = {
        "Dashboard": "⌂  Dashboard",
        "AI Assistant": "✦  AI Assistant",
        "My Tasks": "▤  My Tasks",
        "Reminders": "◷  Reminders",
        "Tools": "◈  AI Tools",
        "Google Integrations": "🔗  Google Integrations",
        "Tool History": "◉  Tool History",
        "Analytics": "📊  Analytics"
    }

    for page_name, page_label in navigation.items():

        if st.button(
            page_label,
            key=f"nav_{page_name}",
            use_container_width=True
        ):
            st.session_state.page = page_name
            st.rerun()

    st.divider()

    st.markdown("### ⚡ Workspace Status")

    st.caption(f"Total Tasks: {total_tasks}")
    st.caption(f"Pending Tasks: {len(pending_tasks)}")
    st.caption(f"Reminders: {total_reminders}")

    st.divider()

    st.caption("TaskPilot AI | Personal Productivity Assistant")


# ================= DASHBOARD =================

if st.session_state.page == "Dashboard":

    st.markdown("""
    <div class="hero">
        <div class="hero-logo">🧭 ✦</div>
        <div class="hero-label">WELCOME TO YOUR SMART WORKSPACE</div>
        <h1>Plan Better. Achieve More.</h1>
        <p>Your intelligent assistant that plans, manages and executes tasks.</p>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("📊 Workspace Overview")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-icon">📋</div>
            <div class="metric-label">Total Tasks</div>
            <div class="metric-value">{total_tasks}</div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-icon">⏳</div>
            <div class="metric-label">Pending Tasks</div>
            <div class="metric-value">{len(pending_tasks)}</div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-icon">✅</div>
            <div class="metric-label">Completed Tasks</div>
            <div class="metric-value">{len(completed_tasks)}</div>
        </div>
        """, unsafe_allow_html=True)

    with col4:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-icon">🔔</div>
            <div class="metric-label">Total Reminders</div>
            <div class="metric-value">{total_reminders}</div>
        </div>
        """, unsafe_allow_html=True)

    st.write("")

    left, right = st.columns(2)

    with left:
        st.markdown("### 🎯 Task Completion")

        st.progress(completion_rate / 100)

        st.caption(
            f"{completion_rate:.1f}% of your tasks completed."
        )

    with right:
        st.markdown("### ⚡ Quick Overview")

        st.markdown(
            f"**Successful Tool Executions:** {len(successful_executions)}"
        )

        st.markdown(
            f"**Failed Tool Executions:** {len(failed_executions)}"
        )

    st.divider()

    st.markdown("### 🚀 Workspace Features")

    f1, f2, f3 = st.columns(3)

    with f1:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon">✦</div>
            <div class="feature-title">AI Assistant</div>
            <div class="feature-description">
                Ask questions and execute tasks using AI.
            </div>
        </div>
        """, unsafe_allow_html=True)

    with f2:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon">📅</div>
            <div class="feature-title">Task Management</div>
            <div class="feature-description">
                Organize tasks and track your progress.
            </div>
        </div>
        """, unsafe_allow_html=True)

    with f3:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon">📊</div>
            <div class="feature-title">AI Analytics</div>
            <div class="feature-description">
                Monitor tool usage and execution performance.
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.divider()

    st.markdown("### 📋 Recent Tasks")

    if tasks:

        for task in tasks[-5:][::-1]:

            status = task.get("status", "Pending")

            st.markdown(
                f"""
                <div class="section-card">
                    <b>{task.get('title', 'Untitled Task')}</b><br>
                    <span style="color:#A9B1C5">
                        {task.get('description', '')}
                    </span><br>
                    <span style="color:#A5ACFF">
                        Status: {status}
                    </span>
                </div>
                """,
                unsafe_allow_html=True
            )

    else:
        st.info("No tasks available. Create your first task using AI Assistant.")

    st.divider()

    st.markdown("### 🔔 Reminder Notifications")

    try:
        notifications = get_unread_notifications()

        if notifications:

            for notification in notifications:

                with st.container(border=True):

                    st.markdown(
                        f"**🔔 {notification.get('title', 'Reminder')}**"
                    )

                    st.caption(
                        notification.get("reminder_time", "")
                    )

                    if st.button(
                        "Mark as Read",
                        key=f"read_{notification['id']}"
                    ):
                        mark_notification_read(notification["id"])
                        st.rerun()

        else:
            st.success("No new reminder notifications.")

    except Exception as error:
        st.warning(f"Notification display error: {error}")


# ================= AI ASSISTANT =================

elif st.session_state.page == "AI Assistant":

    st.title("✦ AI Assistant")

    st.caption(
        "Your intelligent assistant for tasks, reminders, calculations and more."
    )

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    user_input = st.chat_input(
        "Ask TaskPilot AI to do something..."
    )

    if user_input:

        st.session_state.messages.append({
            "role": "user",
            "content": user_input
        })

        with st.chat_message("user"):
            st.markdown(user_input)

        with st.chat_message("assistant"):

            with st.spinner("TaskPilot AI is thinking..."):

                response = run_agent(user_input)

            st.markdown(response)

        st.session_state.messages.append({
            "role": "assistant",
            "content": response
        })


# ================= MY TASKS =================

elif st.session_state.page == "My Tasks":

    st.title("📋 My Tasks")

    st.caption("Manage and track your daily activities.")

    if tasks:

        for task in tasks:

            task_id = task.get("id")
            title = task.get("title", "Untitled Task")
            description = task.get("description", "")
            status = task.get("status", "Pending")

            with st.container(border=True):

                col1, col2 = st.columns([4, 1])

                with col1:

                    st.markdown(f"### {title}")

                    if description:
                        st.write(description)

                    st.caption(f"Status: {status}")

                with col2:

                    if str(status).lower() == "pending":

                        if st.button(
                            "Complete",
                            key=f"complete_{task_id}"
                        ):
                            result = complete_task(int(task_id))
                            st.success(result)
                            st.rerun()

                    else:
                        st.success("Completed")

    else:
        st.info("No tasks found. Ask AI Assistant to create a task.")


# ================= REMINDERS =================

elif st.session_state.page == "Reminders":

    st.title("🔔 Reminders")

    st.caption("View your saved reminders.")

    if reminders:

        for reminder in reminders:

            with st.container(border=True):

                st.markdown(
                    f"### ◷ {reminder.get('title', 'Reminder')}"
                )

                st.write(
                    f"Reminder Time: {reminder.get('reminder_time', '')}"
                )

                st.caption(
                    f"Status: {reminder.get('status', 'Pending')}"
                )

    else:
        st.info("No reminders available.")

    st.divider()

    st.markdown("### 💡 Create a Reminder")

    st.write(
        "Use the AI Assistant to create a reminder. "
        "Example: Remind me tomorrow at 10 AM to study Python."
    )


# ================= AI TOOLS =================

elif st.session_state.page == "Tools":

    st.title("◈ AI Tools")

    st.caption("Tools that help TaskPilot AI perform real actions.")

    tool_data = [
        (
            "🧮",
            "Calculator",
            "Performs mathematical calculations."
        ),
        (
            "📋",
            "Task Manager",
            "Creates, views and completes tasks."
        ),
        (
            "🔔",
            "Reminder Manager",
            "Creates and manages reminders."
        ),
        (
            "🌐",
            "Web Search",
            "Searches online information."
        ),
        (
            "📄",
            "File Generator",
            "Generates and saves text files."
        ),
        (
            "📅",
            "Google Calendar",
            "Creates and views Google Calendar events."
        ),
        (
            "📧",
            "Gmail",
            "Searches messages and creates email drafts."
        ),
        (
            "📊",
            "Tool Analytics",
            "Tracks execution history and performance."
        )
    ]

    columns = st.columns(3)

    for index, tool in enumerate(tool_data):

        with columns[index % 3]:

            st.markdown(
                f"""
                <div class="feature-card">
                    <div class="feature-icon">{tool[0]}</div>
                    <div class="feature-title">{tool[1]}</div>
                    <div class="feature-description">{tool[2]}</div>
                </div>
                """,
                unsafe_allow_html=True
            )

            st.write("")


# ================= GOOGLE INTEGRATIONS =================

elif st.session_state.page == "Google Integrations":

    show_google_integration_page()


# ================= TOOL EXECUTION HISTORY =================

elif st.session_state.page == "Tool History":

    st.title("◉ Tool Execution History")

    st.caption(
        "Track the actions performed by your AI Agent."
    )

    total_executions = len(tool_history)
    successful_count = len(successful_executions)
    failed_count = len(failed_executions)

    c1, c2, c3 = st.columns(3)

    c1.metric("Total Executions", total_executions)
    c2.metric("Successful", successful_count)
    c3.metric("Failed", failed_count)

    st.divider()

    st.markdown("### 🕒 Recent Executions")

    if tool_history:

        for item in tool_history:

            duration = item.get("duration_ms", 0) or 0

            with st.container(border=True):

                st.markdown(
                    f"**🔧 {item.get('tool_name', 'Unknown Tool')}**"
                )

                st.caption(
                    f"Executed: {item.get('executed_at', '')}"
                )

                st.write(
                    f"**Request:** {item.get('user_request', '')}"
                )

                st.write(
                    f"**Status:** {item.get('status', 'Unknown')}"
                )

                st.write(
                    f"**Result:** {item.get('result', '')}"
                )

                st.markdown(
                    f"**⏱️ Execution Time:** `{duration:.4f} ms`"
                )

    else:
        st.info("No tool execution history available yet.")


# ================= ANALYTICS =================

elif st.session_state.page == "Analytics":

    st.title("📊 AI Agent Analytics")

    st.caption(
        "Monitor tool usage, execution performance and activity."
    )

    summary = analytics["summary"]

    total = summary["total_executions"]
    successful = summary["successful"]
    failed = summary["failed"]
    average_time = summary["average_duration"]

    success_rate = (
        successful / total * 100
        if total > 0 else 0
    )

    most_used_tool = (
        analytics["tool_usage"][0]["tool_name"]
        if analytics["tool_usage"]
        else "N/A"
    )

    st.markdown("### 📈 Performance Overview")

    a1, a2, a3, a4 = st.columns(4)

    a1.metric(
        "Total Executions",
        total
    )

    a2.metric(
        "Successful",
        successful
    )

    a3.metric(
        "Failed",
        failed
    )

    a4.metric(
        "Success Rate",
        f"{success_rate:.1f}%"
    )

    st.divider()

    st.markdown("### ⚡ Execution Performance")

    p1, p2 = st.columns(2)

    with p1:

        st.metric(
            "Average Execution Time",
            f"{average_time:.4f} ms"
        )

    with p2:

        st.metric(
            "Most Used Tool",
            most_used_tool
        )

    st.divider()

    st.markdown("### 🔧 Tool Usage Analysis")

    tool_usage = analytics["tool_usage"]

    if tool_usage:

        usage_data = {
            item["tool_name"]: item["usage_count"]
            for item in tool_usage
        }

        st.bar_chart(usage_data)

    else:
        st.info("No tool usage data available yet.")

    st.divider()

    st.markdown("### 📅 Daily Agent Activity")

    daily_usage = analytics["daily_usage"]

    if daily_usage:

        daily_data = {
            item["execution_date"]: item["total"]
            for item in daily_usage
        }

        st.line_chart(daily_data)

    else:
        st.info("No daily activity data available yet.")

    st.divider()

    st.markdown("### 🎯 Execution Success Overview")

    if total > 0:

        st.progress(success_rate / 100)

        st.caption(
            f"{success_rate:.2f}% successful tool executions."
        )

    else:
        st.info("Run your AI Agent tools to generate analytics.")

    st.divider()

    st.caption(
        "TaskPilot AI | Intelligent Productivity & Analytics"
    )
