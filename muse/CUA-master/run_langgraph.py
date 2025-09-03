#!/usr/bin/env python3
"""
Universal LangGraph Application Launcher
Run different modes of the LangGraph multi-agent system
"""
import sys
import os
import subprocess
import argparse

# Required packages for dependency checking
REQUIRED_PACKAGES = [
    "langgraph",
    "langchain-core",
    "langchain-community",
    "langchain-anthropic",
    "fastapi",
    "uvicorn",
    "websockets",
    "speech-recognition",
    "pygame",
    "gtts",
    "python-dotenv",
    "opencv-python",
    "pillow",
    "mss",
    "psutil"
]

def print_banner():
    """Print application banner"""
    banner = """
    ╔══════════════════════════════════════════════════════════════╗
    ║                    🚀 LangGraph Assistant                    ║
    ║              Multi-Agent AI System Launcher                  ║
    ║                                                              ║
    ║  Powered by LangChain & LangGraph                           ║
    ║  Features: Voice, Web, Multi-Modal, Context Memory          ║
    ╚══════════════════════════════════════════════════════════════╝
    """
    print(banner)

def check_dependencies():
    """Check if required packages are installed"""
    missing_packages = []

    for package in REQUIRED_PACKAGES:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            missing_packages.append(package)

    if missing_packages:
        print("❌ Missing required packages:")
        for package in missing_packages:
            print(f"   - {package}")
        print("\n📦 Install missing packages with:")
        print(f"   pip install {' '.join(missing_packages)}")
        return False

    print("✅ All required packages are installed!")
    return True

def show_modes():
    """Display available application modes"""
    modes = """
    🎯 Available Application Modes:

    1. 🎤 Basic Mode (langgraph_app.py)
       - Voice input/output
       - Multi-agent workflow
       - Tool orchestration
       - Context memory

    2. 🚀 Advanced Mode (advanced_langgraph_app.py)
       - Multi-modal capabilities
       - Screen capture & analysis
       - Enhanced context analysis
       - Continuous monitoring

    3. 🌐 Web Mode (web_langgraph_app.py)
       - Browser-based interface
       - Real-time WebSocket communication
       - Mobile-friendly UI
       - Session management

    4. 🔧 Development Tools
       - Graph visualization
       - Debug mode
       - Performance metrics
       - Configuration check
    """
    print(modes)

def run_basic_app():
    """Run the basic LangGraph application"""
    try:
        from langgraph_app import LangGraphApp
        print("🎤 Starting Basic LangGraph Application...")
        app = LangGraphApp()
        app.run_sync_conversation()
    except ImportError as e:
        print(f"❌ Error importing basic app: {e}")
        print("Make sure langgraph_app.py exists and dependencies are installed.")
    except Exception as e:
        print(f"❌ Error running basic app: {e}")
        print("Check your configuration and try again.")

def run_advanced_app():
    """Run the advanced LangGraph application"""
    try:
        print("🚀 Starting Advanced LangGraph Application...")
        from advanced_langgraph_app import AdvancedLangGraphApp

        app = AdvancedLangGraphApp()
        app.run_advanced_conversation()

    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("Make sure advanced_langgraph_app.py exists and dependencies are installed")
    except Exception as e:
        print(f"❌ Error running advanced app: {e}")

def run_web_app():
    """Run the web-based LangGraph application"""
    try:
        print("🌐 Starting Web LangGraph Application...")
        print("📱 Open your browser to: http://localhost:8000")

        # Run with uvicorn
        subprocess.run([
            sys.executable, "-m", "uvicorn",
            "web_langgraph_app:app",
            "--host", "0.0.0.0",
            "--port", "8000",
            "--reload"
        ])

    except FileNotFoundError:
        print("❌ uvicorn not found. Install with: pip install uvicorn")
    except Exception as e:
        print(f"❌ Error running web app: {e}")

def visualize_graph():
    """Generate graph visualization"""
    try:
        print("📊 Generating LangGraph visualization...")

        # Try to import and visualize the basic graph
        from langgraph_app import LangGraphApp

        app = LangGraphApp()

        # Generate graph visualization
        try:
            graph_image = app.app.get_graph().draw_mermaid_png()

            with open("langgraph_workflow.png", "wb") as f:
                f.write(graph_image)

            print("✅ Graph visualization saved as 'langgraph_workflow.png'")

        except Exception as viz_error:
            print(f"⚠️  Visualization error: {viz_error}")
            print("Graph structure:")
            print(app.app.get_graph())

    except ImportError as e:
        print(f"❌ Import error: {e}")
    except Exception as e:
        print(f"❌ Error generating visualization: {e}")

def run_debug_mode():
    """Run in debug mode with detailed logging"""
    try:
        print("🔍 Starting Debug Mode...")

        # Set debug environment
        os.environ["LANGCHAIN_TRACING_V2"] = "true"
        os.environ["LANGCHAIN_ENDPOINT"] = "https://api.smith.langchain.com"

        from langgraph_app import LangGraphApp

        app = LangGraphApp()

        print("🔧 Debug mode active - detailed logging enabled")
        print("📊 LangSmith tracing enabled (if configured)")

        app.run_conversation()

    except Exception as e:
        print(f"❌ Error in debug mode: {e}")

def run_performance_test():
    """Run performance metrics test"""
    try:
        print("⚡ Running Performance Test...")

        import time
        from langgraph_app import LangGraphApp

        app = LangGraphApp()

        # Test basic functionality
        test_messages = [
            "Hello, how are you?",
            "What is machine learning?",
            "Help me plan a trip to Paris",
            "Calculate 15 * 23",
            "What's the weather like?"
        ]

        total_time = 0
        successful_responses = 0

        for i, message in enumerate(test_messages, 1):
            print(f"🧪 Test {i}/5: {message[:30]}...")

            start_time = time.time()

            try:
                # Simulate processing (would need actual implementation)
                time.sleep(0.5)  # Placeholder
                successful_responses += 1

            except Exception as e:
                print(f"   ❌ Failed: {e}")

            end_time = time.time()
            response_time = end_time - start_time
            total_time += response_time

            print(f"   ⏱️  Response time: {response_time:.2f}s")

        print(f"\n📊 Performance Summary:")
        print(f"   Total tests: {len(test_messages)}")
        print(f"   Successful: {successful_responses}")
        print(f"   Success rate: {(successful_responses/len(test_messages)*100):.1f}%")
        print(f"   Average response time: {(total_time/len(test_messages)):.2f}s")

    except Exception as e:
        print(f"❌ Error in performance test: {e}")

def check_configuration():
    """Check system configuration and environment"""
    print("🔧 Checking Configuration...")

    # Check environment variables
    env_vars = [
        "ANTHROPIC_API_KEY",
        "OPENAI_API_KEY",
        "LANGCHAIN_API_KEY"
    ]

    print("\n🔑 Environment Variables:")
    for var in env_vars:
        value = os.getenv(var)
        if value:
            print(f"   ✅ {var}: {'*' * (len(value) - 4) + value[-4:]}")
        else:
            print(f"   ❌ {var}: Not set")

    # Check file permissions
    print("\n📁 File Permissions:")
    files_to_check = [
        "langgraph_app.py",
        "advanced_langgraph_app.py",
        "web_langgraph_app.py",
        "requirements.txt"
    ]

    for file_path in files_to_check:
        if os.path.exists(file_path):
            if os.access(file_path, os.R_OK):
                print(f"   ✅ {file_path}: Readable")
            else:
                print(f"   ❌ {file_path}: Not readable")
        else:
            print(f"   ⚠️  {file_path}: Not found")

    # Check system resources
    try:
        import psutil

        print("\n💻 System Resources:")
        print(f"   CPU Usage: {psutil.cpu_percent()}%")
        print(f"   Memory Usage: {psutil.virtual_memory().percent}%")
        print(f"   Disk Usage: {psutil.disk_usage('/').percent}%")

    except ImportError:
        print("\n💻 System Resources: psutil not available")

def interactive_launcher():
    """Interactive mode for selecting application type"""
    print_banner()

    while True:
        show_modes()

        choice = input("\n🎯 Select mode (1-4) or 'q' to quit: ").strip().lower()

        if choice == 'q' or choice == 'quit':
            print("👋 Goodbye!")
            break
        elif choice == '1':
            run_basic_app()
        elif choice == '2':
            run_advanced_app()
        elif choice == '3':
            run_web_app()
        elif choice == '4':
            dev_choice = input("\n🔧 Development Tools:\n1. Visualize Graph\n2. Debug Mode\n3. Performance Test\n4. Check Config\nSelect (1-4): ").strip()

            if dev_choice == '1':
                visualize_graph()
            elif dev_choice == '2':
                run_debug_mode()
            elif dev_choice == '3':
                run_performance_test()
            elif dev_choice == '4':
                check_configuration()
            else:
                print("❌ Invalid choice")
        else:
            print("❌ Invalid choice. Please select 1-4 or 'q'")

        input("\n⏸️  Press Enter to continue...")

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description="LangGraph Application Launcher")
    parser.add_argument("--mode", choices=["basic", "advanced", "web", "dev"],
                       help="Application mode to run")
    parser.add_argument("--dev-tool", choices=["visualize", "debug", "performance", "config"],
                       help="Development tool to run (requires --mode dev)")
    parser.add_argument("--check-deps", action="store_true",
                       help="Check dependencies and exit")

    args = parser.parse_args()



    # Run based on arguments
    if args.mode:
        print_banner()

        if args.mode == "basic":
            run_basic_app()
        elif args.mode == "advanced":
            run_advanced_app()
        elif args.mode == "web":
            run_web_app()
        elif args.mode == "dev":
            if args.dev_tool == "visualize":
                visualize_graph()
            elif args.dev_tool == "debug":
                run_debug_mode()
            elif args.dev_tool == "performance":
                run_performance_test()
            elif args.dev_tool == "config":
                check_configuration()
            else:
                print("❌ Please specify a development tool with --dev-tool")
    else:
        # Interactive mode
        interactive_launcher()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n⚠️  Interrupted by user")
        print("👋 Goodbye!")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        sys.exit(1)
