#!/usr/bin/env python3
"""
LangGraph System Dashboard Launcher
Convenient script to start the web dashboard with dependency checking
"""

import sys
import subprocess
import os
from pathlib import Path

def check_dependencies():
    """Check if required dependencies are installed."""
    required_packages = [
        'flask',
        'flask_socketio',
        'psutil'
    ]

    missing_packages = []

    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)

    return missing_packages

def install_dependencies():
    """Install missing dependencies."""
    print("🔧 Installing dashboard dependencies...")
    try:
        subprocess.check_call([
            sys.executable, '-m', 'pip', 'install',
            '-r', 'requirements_dashboard.txt'
        ])
        print("✅ Dependencies installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        return False

def check_environment():
    """Check if environment variables are set."""
    required_env_vars = [
        'GOOGLE_API_KEY'  # At minimum, we need this for the AI model
    ]

    missing_vars = []
    for var in required_env_vars:
        if not os.getenv(var):
            missing_vars.append(var)

    if missing_vars:
        print("⚠️  Warning: Missing environment variables:")
        for var in missing_vars:
            print(f"   - {var}")
        print("\n📝 Create a .env file with the following variables:")
        print("   GOOGLE_API_KEY=your_google_api_key")
        print("   EMAIL_ADDRESS=your_email@gmail.com (optional)")
        print("   EMAIL_PASSWORD=your_app_password (optional)")
        print("   SPOONACULAR_API_KEY=your_spoonacular_key (optional)")
        print("   OPENWEATHERMAP_API_KEY=your_openweather_key (optional)")
        print("   FREECURRENCY_API_KEY=your_freecurrency_key (optional)")
        print("\n🚀 Dashboard will still start, but some features may not work.")
        input("\nPress Enter to continue...")

def create_directories():
    """Create necessary directories."""
    directories = ['templates', 'static/css', 'static/js']
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)

def main():
    """Main launcher function."""
    print("🦉 LangGraph System Dashboard Launcher")
    print("=" * 50)

    # Check if we're in the right directory
    if not os.path.exists('main_app.py'):
        print("❌ Error: main_app.py not found!")
        print("   Please run this script from the OWL project directory.")
        sys.exit(1)

    # Check dependencies
    missing_deps = check_dependencies()
    if missing_deps:
        print(f"📦 Missing dependencies: {', '.join(missing_deps)}")
        response = input("Would you like to install them? (y/n): ").strip().lower()
        if response == 'y':
            if not install_dependencies():
                sys.exit(1)
        else:
            print("❌ Cannot start dashboard without required dependencies.")
            sys.exit(1)

    # Create directories
    create_directories()

    # Check environment
    check_environment()

    # Check if web_dashboard.py exists
    if not os.path.exists('web_dashboard.py'):
        print("❌ Error: web_dashboard.py not found!")
        print("   Please ensure the dashboard file is in the current directory.")
        sys.exit(1)

    # Start the dashboard
    print("\n🚀 Starting LangGraph System Dashboard...")
    print("📊 Dashboard URL: http://localhost:5000")
    print("🛑 Press Ctrl+C to stop the server")
    print("=" * 50)

    try:
        # Import and run the dashboard
        from web_dashboard import app, socketio
        socketio.run(app, host='0.0.0.0', port=5000, debug=False, allow_unsafe_werkzeug=True)
    except KeyboardInterrupt:
        print("\n\n👋 Dashboard stopped by user. Goodbye!")
    except Exception as e:
        print(f"\n❌ Error starting dashboard: {e}")
        print("\n🔧 Troubleshooting tips:")
        print("   1. Ensure all dependencies are installed")
        print("   2. Check that port 5000 is not in use")
        print("   3. Verify your .env file contains required API keys")
        sys.exit(1)

if __name__ == "__main__":
    main()
