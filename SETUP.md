# AI Virtual Engineer - Setup Guide

## Complete Installation and Setup Instructions

### Step 1: System Requirements

**Minimum Requirements:**

- CPU: 2 cores
- RAM: 4GB
- Disk: 2GB free space
- OS: Windows 10+, macOS 10.15+, or Linux

**Recommended:**

- CPU: 4+ cores
- RAM: 8GB+
- Disk: 5GB+ free space
- GPU: Optional (for faster embeddings)

### Step 2: Install Python

1. Download Python 3.9 or higher from [python.org](https://python.org)
2. During installation, check "Add Python to PATH"
3. Verify installation:

```bash
python --version
pip --version
```

### Step 3: Install Dependencies

```bash
# Navigate to project directory
cd virtual-engineer

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install all dependencies
pip install -r requirements.txt
```

### Step 4: Configure API Keys

1. Get API keys:
   - OpenAI: https://platform.openai.com/api-keys
   - Google Gemini: https://makersuite.google.com/app/apikey

2. Create `.env` file:

```bash
cp .env.example .env
```

3. Edit `.env` and add your keys:

```env
OPENAI_API_KEY=sk-your-key-here
GEMINI_API_KEY=your-gemini-key-here
```

### Step 5: Optional Tool Setup

#### Docker (Optional)

```bash
# Install Docker Desktop from docker.com
# Verify installation
docker --version
docker ps
```

#### Kubernetes (Optional)

```bash
# Install kubectl from kubernetes.io
# Verify installation
kubectl version --client
```

#### Git (Optional)

```bash
# Install Git from git-scm.com
# Verify installation
git --version
```

### Step 6: Start the Backend

```bash
cd backend
python main.py
```

Expected output:

```
INFO:     Starting AI Virtual Engineer...
INFO:     Agent Engine initialized successfully
INFO:     Memory Manager initialized
INFO:     Tool Manager initialized with 5 tools
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### Step 7: Access the Frontend

**Option 1: Direct File Access**
Open `frontend/index.html` in your browser

**Option 2: HTTP Server**

```bash
cd frontend
python -m http.server 8080
```

Then visit: http://localhost:8080

### Step 8: Test the System

1. Open the dashboard
2. Click on "Chat" tab
3. Send a test message: "Hello, what can you do?"
4. Verify the AI responds

### Common Issues and Solutions

#### Issue: "ModuleNotFoundError"

**Solution:** Reinstall dependencies

```bash
pip install -r requirements.txt --force-reinstall
```

#### Issue: "WebSocket connection failed"

**Solution:**

- Ensure backend is running
- Check if port 8000 is available
- Try using HTTP fallback mode

#### Issue: "API key invalid"

**Solution:**

- Verify API key in `.env` file
- Ensure no extra spaces in the key
- Check if API key is active

#### Issue: "Docker not available"

**Solution:**

- Install Docker Desktop
- Start Docker daemon
- Verify with: `docker ps`

### Advanced Configuration

#### Use Custom Port

```bash
# In .env file
PORT=8080

# Or start with:
uvicorn main:app --host 0.0.0.0 --port 8080
```

#### Enable Debug Mode

```bash
# In .env file
DEBUG=true
LOG_LEVEL=DEBUG
```

#### Use Different LLM Provider

```bash
# In .env file
LLM_PROVIDER=gemini  # or openai
```

### Verification Checklist

- [ ] Python 3.9+ installed
- [ ] Virtual environment activated
- [ ] Dependencies installed
- [ ] `.env` file configured with API keys
- [ ] Backend server starts without errors
- [ ] Frontend accessible in browser
- [ ] Chat interface responds to messages
- [ ] WebSocket connection established

### Next Steps

1. Explore example tasks in `examples/` folder
2. Try different prompts in the chat interface
3. Monitor tasks in the Tasks tab
4. View memory in the Memory tab
5. Check available tools in Tools tab

### Getting Help

- Check logs: `logs/application.log`
- Review error messages in terminal
- Consult README.md for usage examples
- Check API endpoint health: http://localhost:8000/api/health

### Production Deployment

For production use:

1. Use environment variables instead of `.env` file
2. Set up proper authentication
3. Use HTTPS with SSL certificates
4. Configure proper CORS policies
5. Set up logging and monitoring
6. Use production WSGI server (gunicorn)
7. Deploy behind reverse proxy (nginx)

Example production start:

```bash
gunicorn backend.main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000 \
  --timeout 120
```

---

You're now ready to use the AI Virtual Engineer! 🚀
