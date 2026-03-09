# AI Virtual Engineer Agent System

A complete autonomous AI agent system that performs daily tasks of software engineers and DevOps engineers, featuring memory, reasoning, and multi-tool execution capabilities.

![AI Virtual Engineer](https://img.shields.io/badge/AI-Virtual%20Engineer-blue)
![Python](https://img.shields.io/badge/Python-3.9+-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

## 🌟 Features

### Core Capabilities

- **🧠 Memory System**: Short-term and long-term memory with vector database (FAISS/ChromaDB)
- **🤔 Reasoning Engine**: Multi-step planning and decision making
- **🔧 Multi-Tool Support**: Git, Docker, Kubernetes, Shell execution
- **📊 Log Analysis**: Automatic error detection and root cause analysis
- **💬 Chat Interface**: Natural language interaction
- **📈 Analytics Dashboard**: Real-time system monitoring

### Engineering Tasks

- ✅ Debug deployment errors
- ✅ Monitor CI/CD pipelines
- ✅ Analyze application logs
- ✅ Install dependencies automatically
- ✅ Execute Git operations
- ✅ Manage Docker containers
- ✅ Deploy to Kubernetes
- ✅ Generate code patches
- ✅ Answer development questions

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      Frontend Dashboard                      │
│                  (HTML/CSS/JavaScript)                       │
│  • Chat Interface  • Task Monitor  • Memory Viewer          │
└───────────────────────┬─────────────────────────────────────┘
                        │ HTTP/WebSocket
┌───────────────────────▼─────────────────────────────────────┐
│                      FastAPI Backend                         │
│  ┌─────────────────────────────────────────────────────┐   │
│  │              Agent Engine (Consciousness)            │   │
│  │  • Understanding  • Planning  • Execution            │   │
│  └────┬──────────────┬───────────────┬─────────────────┘   │
│       │              │               │                       │
│  ┌────▼────┐   ┌────▼────┐   ┌─────▼──────┐               │
│  │   LLM   │   │ Planner │   │   Memory   │               │
│  │Interface│   │         │   │  Manager   │               │
│  └─────────┘   └─────────┘   └────┬───────┘               │
│                                     │                        │
│  ┌──────────────────────────────────▼───────────────────┐  │
│  │              Vector Database                          │  │
│  │         (FAISS / ChromaDB)                           │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │               Tool Manager                            │  │
│  │  ┌──────┐  ┌────────┐  ┌────────┐  ┌──────────┐    │  │
│  │  │ Git  │  │ Docker │  │  K8s   │  │  Shell   │    │  │
│  │  │ Tool │  │  Tool  │  │  Tool  │  │   Tool   │    │  │
│  │  └──────┘  └────────┘  └────────┘  └──────────┘    │  │
│  │                                                       │  │
│  │  ┌──────────────────────────────────────────┐       │  │
│  │  │         Log Analyzer                     │       │  │
│  │  └──────────────────────────────────────────┘       │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

## 📁 Project Structure

```
AI-Virtual-Engineer/
│
├── backend/
│   ├── main.py                 # FastAPI server
│   ├── agent_engine.py         # Core agent logic
│   ├── planner.py              # Task planning
│   ├── llm_interface.py        # LLM integration
│   ├── memory_manager.py       # Memory system
│   ├── tool_manager.py         # Tool orchestration
│   └── log_analyzer.py         # Log analysis
│
├── tools/
│   ├── git_tool.py            # Git operations
│   ├── docker_tool.py         # Docker management
│   ├── kubernetes_tool.py     # Kubernetes operations
│   └── shell_tool.py          # Shell commands
│
├── memory/
│   ├── embeddings.py          # Vector embeddings
│   ├── vector_store.py        # Vector database
│   └── data/                  # Persistent storage
│
├── frontend/
│   ├── index.html             # Dashboard UI
│   ├── style.css              # Styling
│   └── script.js              # Frontend logic
│
├── requirements.txt           # Python dependencies
├── README.md                  # This file
└── .env.example              # Environment variables template
```

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- Node.js (optional, for frontend development)
- Docker (optional, for container operations)
- Kubernetes CLI (optional, for K8s operations)

### Installation

1. **Clone the repository**

```bash
git clone <repository-url>
cd virtual-engineer
```

2. **Create virtual environment**

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**

```bash
pip install -r requirements.txt
```

4. **Configure environment variables**

```bash
cp .env.example .env
# Edit .env and add your API keys
```

5. **Start the backend server**

```bash
cd backend
python main.py
```

6. **Open the frontend**
   Open `frontend/index.html` in your browser or serve it with a static file server:

```bash
cd frontend
python -m http.server 8080
```

Visit: `http://localhost:8080`

## 🔑 Configuration

Create a `.env` file in the project root:

```env
# LLM API Keys
OPENAI_API_KEY=your_openai_key_here
GEMINI_API_KEY=your_gemini_key_here

# Server Configuration
HOST=0.0.0.0
PORT=8000

# Memory Configuration
MEMORY_TYPE=chromadb  # Options: chromadb, faiss, fallback
MEMORY_PATH=memory/data

# Agent Configuration
MAX_SHORT_TERM_MEMORY=100
DEFAULT_TIMEOUT=60
```

## 📖 Usage Examples

### Example 1: Analyze CI/CD Pipeline Failure

**Input:**

```
Analyze the CI/CD pipeline failure in the deployment job
```

**Agent Workflow:**

1. Searches memory for similar pipeline failures
2. Creates analysis plan:
   - Read pipeline logs
   - Identify error patterns
   - Determine root cause
   - Suggest fix
3. Executes log analysis tool
4. Stores solution in memory
5. Returns detailed report with fix suggestions

### Example 2: Debug Deployment Error

**Input:**

```
Debug the deployment error: "Connection refused on port 5432"
```

**Agent Actions:**

1. Identifies error type (connection issue)
2. Checks if database service is running
3. Verifies network connectivity
4. Checks firewall rules
5. Suggests fix: "Start PostgreSQL service or verify connection string"

### Example 3: Install Missing Dependencies

**Input:**

```
Install missing Python dependencies from requirements.txt
```

**Agent Execution:**

1. Checks if requirements.txt exists
2. Verifies Python environment
3. Executes: `pip install -r requirements.txt`
4. Verifies installation
5. Reports success/failure

### Example 4: Docker Container Management

**Input:**

```
List all running Docker containers and restart the api-service container
```

**Agent Steps:**

1. Executes: `docker ps`
2. Displays running containers
3. Finds api-service container
4. Executes: `docker restart api-service`
5. Verifies container status

## 🛠️ API Endpoints

### Chat

```http
POST /api/chat
Content-Type: application/json

{
  "message": "Your message here",
  "session_id": "optional_session_id"
}
```

### Execute Task

```http
POST /api/task
Content-Type: application/json

{
  "task": "Task description",
  "context": {},
  "priority": "medium"
}
```

### Search Memory

```http
POST /api/memory/search
Content-Type: application/json

{
  "query": "search query",
  "limit": 5
}
```

### List Tools

```http
GET /api/tools
```

### Get Analytics

```http
GET /api/analytics
```

## 🧪 Example Task Scenarios

### Scenario 1: Complete Deployment Pipeline

```python
# Agent receives task
task = "Build Docker image, push to registry, and deploy to Kubernetes"

# Agent creates plan:
# 1. Build Docker image from current directory
# 2. Tag image with version
# 3. Push to Docker registry
# 4. Apply Kubernetes deployment manifest
# 5. Verify deployment status

# Execution results stored in memory for future reference
```

### Scenario 2: Troubleshooting Application Crash

```python
# Agent receives error report
error = "Application crashed with OutOfMemoryError"

# Agent workflow:
# 1. Searches memory for similar errors
# 2. Analyzes heap memory configuration
# 3. Checks system resources
# 4. Suggests: "Increase JVM heap size with -Xmx4g"
# 5. Stores solution for future use
```

## 🎯 Workflow Example

```
User Request
     ↓
┌─────────────────────┐
│  Agent Receives     │
│  Understands Intent │
└──────────┬──────────┘
           ↓
┌─────────────────────┐
│  Search Memory      │
│  (Similar Problems) │
└──────────┬──────────┘
           ↓
┌─────────────────────┐
│  Create Plan        │
│  (Step by Step)     │
└──────────┬──────────┘
           ↓
┌─────────────────────┐
│  Select Tools       │
│  Execute Steps      │
└──────────┬──────────┘
           ↓
┌─────────────────────┐
│  Analyze Results    │
│  Update Memory      │
└──────────┬──────────┘
           ↓
┌─────────────────────┐
│  Return Response    │
│  with Actions Taken │
└─────────────────────┘
```

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Commit changes: `git commit -am 'Add feature'`
4. Push to branch: `git push origin feature-name`
5. Submit a Pull Request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- OpenAI for GPT models
- Google for Gemini models
- LangChain framework
- ChromaDB and FAISS for vector storage
- FastAPI framework

## 📞 Support

For issues, questions, or contributions, please open an issue on GitHub or contact the maintainers.

---

**Built with ❤️ for autonomous software engineering**
