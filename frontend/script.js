/**
 * AI Virtual Engineer Frontend
 * Handles UI interactions and API communication
 */

const API_BASE_URL = 'http://localhost:8000';
let ws = null;
let currentSession = null;

// State
const state = {
    tasks: [],
    memories: [],
    tools: [],
    analytics: {},
    connected: false
};

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    initializeApp();
    setupEventListeners();
    connectWebSocket();
});

function initializeApp() {
    console.log('Initializing AI Virtual Engineer...');
    
    // Load initial data
    loadAnalytics();
    loadTools();
    
    // Set random session ID
    currentSession = generateSessionId();
}

function setupEventListeners() {
    // Navigation
    document.querySelectorAll('.nav-item').forEach(item => {
        item.addEventListener('click', (e) => {
            switchView(e.currentTarget.dataset.view);
        });
    });
    
    // Chat
    const chatInput = document.getElementById('chatInput');
    const sendBtn = document.getElementById('sendBtn');
    
    sendBtn.addEventListener('click', sendMessage);
    chatInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    });
    
    // Auto-resize chat input
    chatInput.addEventListener('input', function() {
        this.style.height = 'auto';
        this.style.height = Math.min(this.scrollHeight, 120) + 'px';
    });
    
    // Example prompts
    document.querySelectorAll('.example-prompt').forEach(btn => {
        btn.addEventListener('click', (e) => {
            chatInput.value = e.target.textContent;
            sendMessage();
        });
    });
    
    // Clear chat
    document.getElementById('clearChat')?.addEventListener('click', clearChat);
    
    // Task modal
    document.getElementById('newTaskBtn')?.addEventListener('click', () => {
        document.getElementById('taskModal').classList.add('active');
    });
    
    document.getElementById('closeTaskModal')?.addEventListener('click', closeTaskModal);
    document.getElementById('cancelTaskBtn')?.addEventListener('click', closeTaskModal);
    document.getElementById('createTaskBtn')?.addEventListener('click', createTask);
    
    // Memory search
    document.getElementById('memorySearch')?.addEventListener('input', (e) => {
        searchMemory(e.target.value);
    });
    
    // Task filters
    document.querySelectorAll('.task-filters .filter-btn').forEach(btn => {
        btn.addEventListener('click', (e) => {
            filterTasks(e.target.dataset.filter);
        });
    });
}

// WebSocket Connection
function connectWebSocket() {
    try {
        ws = new WebSocket('ws://localhost:8000/ws');
        
        ws.onopen = () => {
            console.log('WebSocket connected');
            updateConnectionStatus(true);
        };
        
        ws.onmessage = (event) => {
            const data = JSON.parse(event.data);
            handleWebSocketMessage(data);
        };
        
        ws.onerror = (error) => {
            console.error('WebSocket error:', error);
            updateConnectionStatus(false);
        };
        
        ws.onclose = () => {
            console.log('WebSocket disconnected');
            updateConnectionStatus(false);
            
            // Attempt reconnect after 5 seconds
            setTimeout(connectWebSocket, 5000);
        };
    } catch (error) {
        console.error('Failed to connect WebSocket:', error);
        updateConnectionStatus(false);
    }
}

function handleWebSocketMessage(data) {
    console.log('WebSocket message:', data);
    
    if (data.type === 'response') {
        displayAssistantMessage(data.data.response, data.data.actions);
    } else if (data.type === 'task_update') {
        updateTaskStatus(data.task_id, data.update);
    } else if (data.type === 'task_started') {
        addTaskToList(data.task_id);
    }
}

function updateConnectionStatus(connected) {
    state.connected = connected;
    const statusEl = document.getElementById('connectionStatus');
    
    if (connected) {
        statusEl.classList.add('connected');
        statusEl.classList.remove('disconnected');
        statusEl.querySelector('.status-text').textContent = 'Connected';
    } else {
        statusEl.classList.add('disconnected');
        statusEl.classList.remove('connected');
        statusEl.querySelector('.status-text').textContent = 'Disconnected';
    }
}

// Navigation
function switchView(viewName) {
    // Update nav items
    document.querySelectorAll('.nav-item').forEach(item => {
        item.classList.remove('active');
    });
    document.querySelector(`[data-view="${viewName}"]`).classList.add('active');
    
    // Update view panels
    document.querySelectorAll('.view-panel').forEach(panel => {
        panel.classList.remove('active');
    });
    document.getElementById(`${viewName}View`).classList.add('active');
    
    // Load view-specific data
    if (viewName === 'tasks') {
        loadTasks();
    } else if (viewName === 'memory') {
        loadMemories();
    } else if (viewName === 'tools') {
        loadTools();
    } else if (viewName === 'analytics') {
        loadAnalytics();
    }
}

// Chat Functions
async function sendMessage() {
    const input = document.getElementById('chatInput');
    const message = input.value.trim();
    
    if (!message) return;
    
    // Display user message
    displayUserMessage(message);
    input.value = '';
    input.style.height = 'auto';
    
    // Remove welcome message
    const welcome = document.querySelector('.welcome-message');
    if (welcome) welcome.remove();
    
    // Disable send button
    const sendBtn = document.getElementById('sendBtn');
    sendBtn.disabled = true;
    
    // Send via WebSocket if connected, otherwise use HTTP
    if (state.connected && ws && ws.readyState === WebSocket.OPEN) {
        ws.send(JSON.stringify({
            type: 'chat',
            message: message,
            session_id: currentSession
        }));
    } else {
        // Fallback to HTTP
        try {
            const response = await fetch(`${API_BASE_URL}/api/chat`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    message: message,
                    session_id: currentSession
                })
            });
            
            const data = await response.json();
            displayAssistantMessage(data.response, data.actions_taken);
        } catch (error) {
            console.error('Error sending message:', error);
            displayErrorMessage('Failed to send message. Please check if the server is running.');
        }
    }
    
    sendBtn.disabled = false;
}

function displayUserMessage(message) {
    const messagesContainer = document.getElementById('chatMessages');
    
    const messageEl = document.createElement('div');
    messageEl.className = 'message user';
    messageEl.innerHTML = `
        <div class="message-avatar">
            <i class="fas fa-user"></i>
        </div>
        <div class="message-content">
            ${escapeHtml(message)}
        </div>
    `;
    
    messagesContainer.appendChild(messageEl);
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

function displayAssistantMessage(message, actions = []) {
    const messagesContainer = document.getElementById('chatMessages');
    
    let actionsHtml = '';
    if (actions && actions.length > 0) {
        actionsHtml = '<div class="message-actions">';
        actions.forEach(action => {
            const statusClass = action.status === 'success' ? 'success' : 'error';
            actionsHtml += `
                <div class="action-item ${statusClass}">
                    <strong>${action.step || 'Action'}:</strong> ${action.status}
                </div>
            `;
        });
        actionsHtml += '</div>';
    }
    
    const messageEl = document.createElement('div');
    messageEl.className = 'message assistant';
    messageEl.innerHTML = `
        <div class="message-avatar">
            <i class="fas fa-robot"></i>
        </div>
        <div class="message-content">
            ${escapeHtml(message)}
            ${actionsHtml}
        </div>
    `;
    
    messagesContainer.appendChild(messageEl);
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

function displayErrorMessage(message) {
    const messagesContainer = document.getElementById('chatMessages');
    
    const messageEl = document.createElement('div');
    messageEl.className = 'message assistant';
    messageEl.innerHTML = `
        <div class="message-avatar">
            <i class="fas fa-exclamation-triangle"></i>
        </div>
        <div class="message-content" style="background: var(--error-color);">
            ${escapeHtml(message)}
        </div>
    `;
    
    messagesContainer.appendChild(messageEl);
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

function clearChat() {
    const messagesContainer = document.getElementById('chatMessages');
    messagesContainer.innerHTML = `
        <div class="welcome-message">
            <i class="fas fa-robot"></i>
            <h3>Welcome to AI Virtual Engineer</h3>
            <p>I can help you with software engineering and DevOps tasks. Ask me anything!</p>
            <div class="example-prompts">
                <button class="example-prompt">Analyze deployment errors</button>
                <button class="example-prompt">Check Docker containers</button>
                <button class="example-prompt">Review application logs</button>
                <button class="example-prompt">Git status and commits</button>
            </div>
        </div>
    `;
    
    // Re-attach event listeners
    document.querySelectorAll('.example-prompt').forEach(btn => {
        btn.addEventListener('click', (e) => {
            document.getElementById('chatInput').value = e.target.textContent;
            sendMessage();
        });
    });
}

// Task Functions
async function createTask() {
    const description = document.getElementById('taskDescription').value.trim();
    const priority = document.getElementById('taskPriority').value;
    
    if (!description) {
        alert('Please enter a task description');
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE_URL}/api/task`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                task: description,
                priority: priority,
                context: {}
            })
        });
        
        const data = await response.json();
        
        if (data.task_id) {
            state.tasks.push(data);
            displayTask(data);
            closeTaskModal();
            
            // Clear form
            document.getElementById('taskDescription').value = '';
        }
    } catch (error) {
        console.error('Error creating task:', error);
        alert('Failed to create task');
    }
}

function closeTaskModal() {
    document.getElementById('taskModal').classList.remove('active');
}

async function loadTasks() {
    // In a real implementation, fetch from API
    displayTasks(state.tasks);
}

function displayTasks(tasks) {
    const tasksList = document.getElementById('tasksList');
    
    if (tasks.length === 0) {
        tasksList.innerHTML = `
            <div class="empty-state">
                <i class="fas fa-clipboard-list"></i>
                <p>No tasks yet</p>
            </div>
        `;
        return;
    }
    
    tasksList.innerHTML = '';
    tasks.forEach(task => {
        displayTask(task);
    });
}

function displayTask(task) {
    const tasksList = document.getElementById('tasksList');
    
    const taskEl = document.createElement('div');
    taskEl.className = `task-card ${task.status}`;
    taskEl.innerHTML = `
        <div class="task-header">
            <div class="task-title">${escapeHtml(task.task || task.result)}</div>
            <span class="task-status ${task.status}">${task.status}</span>
        </div>
        <div class="task-meta">
            <small>Task ID: ${task.task_id}</small>
        </div>
        ${task.steps ? `
            <div class="task-steps">
                ${task.steps.map(step => `
                    <div class="step">${escapeHtml(step.description || '')}</div>
                `).join('')}
            </div>
        ` : ''}
    `;
    
    tasksList.appendChild(taskEl);
}

function filterTasks(filter) {
    document.querySelectorAll('.task-filters .filter-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    event.target.classList.add('active');
    
    const filteredTasks = filter === 'all' 
        ? state.tasks 
        : state.tasks.filter(t => t.status === filter);
    
    displayTasks(filteredTasks);
}

function addTaskToList(taskId) {
    // Placeholder for real-time task addition
    console.log('Task started:', taskId);
}

function updateTaskStatus(taskId, update) {
    // Placeholder for real-time task updates
    console.log('Task update:', taskId, update);
}

// Memory Functions
async function loadMemories() {
    try {
        const response = await fetch(`${API_BASE_URL}/api/memory/recent?limit=20`);
        const data = await response.json();
        
        if (data.success) {
            state.memories = data.memories;
            displayMemories(data.memories);
        }
    } catch (error) {
        console.error('Error loading memories:', error);
    }
}

function displayMemories(memories) {
    const memoryList = document.getElementById('memoryList');
    
    if (memories.length === 0) {
        memoryList.innerHTML = `
            <div class="empty-state">
                <i class="fas fa-brain"></i>
                <p>No memories stored yet</p>
            </div>
        `;
        return;
    }
    
    memoryList.innerHTML = '';
    memories.forEach(memory => {
        const memoryEl = document.createElement('div');
        memoryEl.className = 'memory-item';
        memoryEl.innerHTML = `
            <div class="memory-content">
                <strong>${memory.type}</strong>
                <p>${JSON.stringify(memory).substring(0, 100)}...</p>
                <small>${memory.timestamp}</small>
            </div>
        `;
        memoryList.appendChild(memoryEl);
    });
}

async function searchMemory(query) {
    if (!query) {
        loadMemories();
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE_URL}/api/memory/search`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                query: query,
                limit: 10
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            displayMemories(data.results);
        }
    } catch (error) {
        console.error('Error searching memory:', error);
    }
}

// Tools Functions
async function loadTools() {
    try {
        const response = await fetch(`${API_BASE_URL}/api/tools`);
        const data = await response.json();
        
        if (data.success) {
            state.tools = data.tools;
            displayTools(data.tools);
        }
    } catch (error) {
        console.error('Error loading tools:', error);
    }
}

function displayTools(tools) {
    const toolsGrid = document.getElementById('toolsGrid');
    
    if (tools.length === 0) {
        return;
    }
    
    toolsGrid.innerHTML = '';
    tools.forEach(tool => {
        const toolEl = document.createElement('div');
        toolEl.className = 'tool-card';
        
        const icon = getToolIcon(tool.name);
        
        toolEl.innerHTML = `
            <div class="tool-icon">
                <i class="${icon}"></i>
            </div>
            <div class="tool-name">${tool.name}</div>
            <div class="tool-description">${tool.description}</div>
        `;
        
        toolsGrid.appendChild(toolEl);
    });
}

function getToolIcon(toolName) {
    const icons = {
        git: 'fab fa-git-alt',
        docker: 'fab fa-docker',
        kubernetes: 'fas fa-dharmachakra',
        shell: 'fas fa-terminal',
        log_analyzer: 'fas fa-chart-line'
    };
    
    return icons[toolName] || 'fas fa-wrench';
}

// Analytics Functions
async function loadAnalytics() {
    try {
        const response = await fetch(`${API_BASE_URL}/api/analytics`);
        const data = await response.json();
        
        state.analytics = data;
        displayAnalytics(data);
    } catch (error) {
        console.error('Error loading analytics:', error);
    }
}

function displayAnalytics(analytics) {
    document.getElementById('totalTasksCount').textContent = analytics.total_tasks || 0;
    document.getElementById('activeSessions').textContent = analytics.active_sessions || 0;
    
    // Update sidebar stats
    document.getElementById('activeTasks').textContent = analytics.total_tasks || 0;
    document.getElementById('memorySize').textContent = analytics.memory_size || 0;
    document.getElementById('toolsCount').textContent = analytics.tools_available || 0;
}

// Utility Functions
function generateSessionId() {
    return 'session_' + Math.random().toString(36).substring(2, 15);
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Auto-refresh analytics every 30 seconds
setInterval(() => {
    loadAnalytics();
}, 30000);
