"""
Quick Start Script for AI Virtual Engineer
Automatically sets up and starts the system
"""

import os
import sys
import subprocess
import platform

def print_header(text):
    """Print formatted header"""
    print("\n" + "="*60)
    print(f"  {text}")
    print("="*60 + "\n")

def check_python_version():
    """Check if Python version is 3.9+"""
    print_header("Checking Python Version")
    
    version = sys.version_info
    print(f"Python version: {version.major}.{version.minor}.{version.micro}")
    
    if version.major < 3 or (version.major == 3 and version.minor < 9):
        print("❌ Error: Python 3.9 or higher is required")
        print("Please install Python 3.9+ from https://python.org")
        sys.exit(1)
    
    print("✅ Python version is compatible")

def create_virtual_environment():
    """Create virtual environment if it doesn't exist"""
    print_header("Setting Up Virtual Environment")
    
    if os.path.exists("venv"):
        print("✅ Virtual environment already exists")
        return
    
    print("Creating virtual environment...")
    subprocess.run([sys.executable, "-m", "venv", "venv"], check=True)
    print("✅ Virtual environment created")

def get_pip_command():
    """Get the pip command based on OS"""
    if platform.system() == "Windows":
        return os.path.join("venv", "Scripts", "pip.exe")
    else:
        return os.path.join("venv", "bin", "pip")

def get_python_command():
    """Get the python command based on OS"""
    if platform.system() == "Windows":
        return os.path.join("venv", "Scripts", "python.exe")
    else:
        return os.path.join("venv", "bin", "python")

def install_dependencies():
    """Install required Python packages"""
    print_header("Installing Dependencies")
    
    pip_cmd = get_pip_command()
    
    print("Upgrading pip...")
    subprocess.run([pip_cmd, "install", "--upgrade", "pip"], check=True)
    
    print("\nInstalling required packages...")
    print("This may take a few minutes...")
    subprocess.run([pip_cmd, "install", "-r", "requirements.txt"], check=True)
    
    print("✅ All dependencies installed")

def create_env_file():
    """Create .env file from example if it doesn't exist"""
    print_header("Configuring Environment")
    
    if os.path.exists(".env"):
        print("✅ .env file already exists")
        return
    
    if os.path.exists(".env.example"):
        print("Creating .env file from template...")
        with open(".env.example", "r") as src:
            content = src.read()
        
        with open(".env", "w") as dst:
            dst.write(content)
        
        print("✅ .env file created")
        print("\n⚠️  IMPORTANT: Please edit .env and add your API keys:")
        print("   - OPENAI_API_KEY (get from https://platform.openai.com/api-keys)")
        print("   - GEMINI_API_KEY (get from https://makersuite.google.com/app/apikey)")
        print("\nPress Enter to continue after adding API keys...")
        input()
    else:
        print("⚠️  Warning: .env.example not found")

def create_directories():
    """Create necessary directories"""
    print_header("Creating Directories")
    
    directories = [
        "memory/data",
        "logs",
        "examples"
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"✅ Created: {directory}")

def check_optional_tools():
    """Check for optional tools"""
    print_header("Checking Optional Tools")
    
    tools = {
        "docker": "Docker",
        "kubectl": "Kubernetes CLI",
        "git": "Git"
    }
    
    for cmd, name in tools.items():
        try:
            subprocess.run([cmd, "--version"], 
                         capture_output=True, 
                         check=True)
            print(f"✅ {name} is installed")
        except (subprocess.CalledProcessError, FileNotFoundError):
            print(f"⚠️  {name} is not installed (optional)")

def start_backend():
    """Start the backend server"""
    print_header("Starting Backend Server")
    
    python_cmd = get_python_command()
    
    print("Starting AI Virtual Engineer backend...")
    print("Server will start on http://localhost:8000")
    print("\nPress Ctrl+C to stop the server\n")
    
    try:
        subprocess.run([python_cmd, "backend/main.py"], check=True)
    except KeyboardInterrupt:
        print("\n\n✅ Server stopped")
    except Exception as e:
        print(f"\n❌ Error starting server: {e}")
        print("\nTroubleshooting:")
        print("1. Check if port 8000 is available")
        print("2. Verify .env file has API keys")
        print("3. Check logs/application.log for details")

def main():
    """Main setup and start function"""
    print("\n")
    print("╔═══════════════════════════════════════════════════════╗")
    print("║                                                       ║")
    print("║        AI VIRTUAL ENGINEER - Quick Start             ║")
    print("║                                                       ║")
    print("╚═══════════════════════════════════════════════════════╝")
    
    try:
        # Run setup steps
        check_python_version()
        create_virtual_environment()
        install_dependencies()
        create_env_file()
        create_directories()
        check_optional_tools()
        
        # Final instructions
        print_header("Setup Complete!")
        print("✅ All setup steps completed successfully")
        print("\nTo access the dashboard:")
        print("1. Open frontend/index.html in your browser")
        print("   OR")
        print("2. In another terminal, run: cd frontend && python -m http.server 8080")
        print("   Then visit: http://localhost:8080")
        print("\n" + "="*60 + "\n")
        
        # Ask if user wants to start backend
        response = input("Start backend server now? (y/n): ").strip().lower()
        
        if response == 'y':
            start_backend()
        else:
            print("\nTo start the backend later, run:")
            if platform.system() == "Windows":
                print("  venv\\Scripts\\python.exe backend/main.py")
            else:
                print("  venv/bin/python backend/main.py")
    
    except KeyboardInterrupt:
        print("\n\n❌ Setup interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error during setup: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
