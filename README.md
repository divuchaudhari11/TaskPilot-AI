# 🧭 TaskPilot AI – Intelligent Productivity Agent

An intelligent AI-powered productivity assistant built with **Google Gemini** and **Streamlit**. TaskPilot AI understands user requests, selects appropriate tools, and performs tasks through automated tool execution.

## 🚀 Live Demo

**Try TaskPilot AI:**  
https://taskpilot-ai-vmt5hfjxeqgdwu5td9w82c.streamlit.app/

## 📌 Project Overview

TaskPilot AI is an AI agent designed to simplify everyday productivity. Unlike a basic chatbot, it can use multiple tools to perform real actions such as managing tasks, creating reminders, performing calculations, searching the web, and generating text files.

It also tracks tool execution history and provides analytics to monitor agent performance.

## ✨ Key Features

- 🤖 **AI Agent:** Intelligent decision-making powered by Google Gemini.
- 📝 **Task Management:** Create, view, and complete tasks.
- ⏰ **Smart Reminders:** Schedule reminders with automatic notifications.
- 🧮 **Calculator:** Perform mathematical calculations.
- 🌐 **Web Search:** Search for online information.
- 📄 **File Generator:** Generate and save text files.
- 📊 **Tool Execution History:** Track tool usage, status, and execution time.
- 📈 **Analytics Dashboard:** Monitor tool performance and usage statistics.
- 🔄 **Multi-Tool Execution:** Execute multiple tools for a single request.
- 🛡️ **Error Handling:** Handle tool failures and temporary API errors.
- ☁️ **Cloud Deployment:** Access the application online through Streamlit Community Cloud.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming |
| Google Gemini API | AI agent intelligence |
| Streamlit | Interactive web interface |
| SQLite | Database management |
| APScheduler | Automatic reminder scheduling |
| DuckDuckGo Search | Web search |
| Git & GitHub | Version control |
| Streamlit Community Cloud | Cloud deployment |

## 📂 Project Structure

```text
TaskPilot-AI/
│
├── app.py
├── config.py
├── requirements.txt
├── .gitignore
├── README.md
│
├── database/
│   ├── __init__.py
│   └── db.py
│
├── tools/
│   ├── __init__.py
│   ├── ai_agent.py
│   ├── calculator.py
│   ├── task_manager.py
│   ├── reminder_manager.py
│   ├── reminder_scheduler.py
│   ├── web_search.py
│   ├── file_generator.py
│   └── tool_history.py
│
└── generated_files/
```

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/divuchaudhari11/TaskPilot-AI.git
```

### 2. Navigate to Project Directory

```bash
cd TaskPilot-AI
```

### 3. Create Virtual Environment

```bash
python -m venv venv
```

### 4. Activate Virtual Environment

Windows:

```bash
venv\Scripts\activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure Gemini API Key

Create a `.env` file in the root directory:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Replace `your_gemini_api_key` with your own Gemini API key.

**Important:** Never upload your `.env` file or API key to GitHub.

### 7. Run the Application

```bash
streamlit run app.py
```

The application will open in your browser.

## 🧠 How It Works

1. The user enters a request through the Streamlit interface.
2. Google Gemini understands the request.
3. The AI agent selects the appropriate tool or tools.
4. Selected tools execute the requested operations.
5. Tool execution details are stored in SQLite.
6. Results are displayed to the user through the dashboard.

## 📊 Performance Tracking

TaskPilot AI maintains tool execution records, including:

- Total tool executions
- Successful executions
- Failed executions
- Average execution time
- Individual tool usage statistics
- Daily execution activity

## 🔐 Security

- API keys are stored in environment variables or Streamlit Secrets.
- `.env` files are excluded through `.gitignore`.
- Local database files are excluded from Git tracking.
- API keys should never be committed to GitHub.

## 🔮 Future Enhancements

- Voice-based AI interaction
- Google Calendar integration
- Gmail integration
- Advanced AI planning
- User authentication

## 👨‍💻 Author

**Divesh Chaudhari**

GitHub: https://github.com/divuchaudhari11

Project Repository: https://github.com/divuchaudhari11/TaskPilot-AI

## ⭐ Support

If you find this project interesting, consider giving it a star on GitHub!