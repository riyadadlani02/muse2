#!/usr/bin/env python3
"""
LangGraph System Dashboard Demo
Simple demo script to showcase dashboard capabilities
"""

import requests
from datetime import datetime

def test_dashboard_api():
    """Test the dashboard API endpoints."""
    base_url = "http://localhost:5000"

    print("🧪 Testing OWL Dashboard API Endpoints")
    print("=" * 50)

    # Test endpoints
    endpoints = [
        ("/api/tools", "GET", "Tools Information"),
        ("/api/system-info", "GET", "System Information"),
        ("/api/history", "GET", "Conversation History"),
    ]

    for endpoint, method, description in endpoints:
        try:
            print(f"\n📡 Testing {description}")
            print(f"   URL: {base_url}{endpoint}")

            response = requests.get(f"{base_url}{endpoint}", timeout=5)

            if response.status_code == 200:
                data = response.json()
                print(f"   ✅ Status: {response.status_code}")

                if endpoint == "/api/tools":
                    print(f"   🛠️  Tools found: {len(data.get('tools', []))}")
                elif endpoint == "/api/system-info":
                    print(f"   💻 CPU: {data.get('cpu_percent', 'N/A')}%")
                    print(f"   🧠 Memory: {data.get('memory_percent', 'N/A')}%")
                    print(f"   👥 Sessions: {data.get('active_sessions', 'N/A')}")
                elif endpoint == "/api/history":
                    print(f"   💬 Messages: {len(data.get('history', []))}")

            else:
                print(f"   ❌ Status: {response.status_code}")

        except requests.exceptions.RequestException as e:
            print(f"   ❌ Connection Error: {e}")
            print(f"   💡 Make sure the dashboard is running on {base_url}")

def generate_demo_queries():
    """Generate sample queries to demonstrate tool capabilities."""
    demo_queries = [
        {
            "category": "🔍 Web Search",
            "query": "Search for the latest news about artificial intelligence",
            "description": "Demonstrates web search tool with browser automation"
        },
        {
            "category": "📧 Email",
            "query": "Send an email with subject 'Test from OWL' and body 'This is a test email from the OWL system'",
            "description": "Shows email sending capabilities"
        },
        {
            "category": "🍳 Recipe",
            "query": "Find a recipe for chocolate chip cookies",
            "description": "Uses Spoonacular API for recipe search"
        },
        {
            "category": "🌍 Translation",
            "query": "Translate 'Hello, how are you?' to French",
            "description": "Demonstrates language translation tool"
        },
        {
            "category": "🌤️ Weather",
            "query": "What's the weather like in New York?",
            "description": "Fetches current weather data"
        },
        {
            "category": "💱 Currency",
            "query": "Convert 100 USD to EUR",
            "description": "Shows currency conversion tool"
        },
        {
            "category": "🎓 Education",
            "query": "Explain quantum computing in simple terms",
            "description": "Educational content generation"
        },
        {
            "category": "🧮 Calculation",
            "query": "Calculate 15% tip on a $85 bill",
            "description": "Mathematical calculations"
        },
        {
            "category": "✈️ Travel",
            "query": "Plan a 3-day trip to Tokyo",
            "description": "Travel planning assistance"
        },
        {
            "category": "📊 System",
            "query": "Show current system information",
            "description": "System monitoring and info"
        }
    ]

    print("\n🎯 Demo Query Suggestions")
    print("=" * 50)
    print("Copy and paste these queries into the dashboard chat:")
    print()

    for i, demo in enumerate(demo_queries, 1):
        print(f"{i:2d}. {demo['category']}")
        print(f"    Query: \"{demo['query']}\"")
        print(f"    Info:  {demo['description']}")
        print()

def show_dashboard_features():
    """Display dashboard features and capabilities."""
    print("\n🎨 Dashboard Features Overview")
    print("=" * 50)

    features = [
        ("💬 Real-time Chat", "WebSocket-powered instant messaging with typing indicators"),
        ("🛠️ Tool Showcase", "Visual display of all 17+ integrated AI tools"),
        ("📊 System Monitor", "Live CPU, memory, and performance metrics"),
        ("📱 Responsive Design", "Works on desktop, tablet, and mobile devices"),
        ("🔄 Auto-refresh", "Real-time updates every 10 seconds"),
        ("💾 Export Data", "Download conversation history as JSON"),
        ("🎯 Session Management", "Unique sessions with persistent history"),
        ("🔐 Secure", "Environment variable-based API key management"),
        ("⚡ Fast", "Optimized for performance with minimal overhead"),
        ("🎨 Modern UI", "Beautiful gradient design with smooth animations")
    ]

    for feature, description in features:
        print(f"{feature:<20} {description}")

def main():
    """Main demo function."""
    print("🦉 LangGraph System Dashboard Demo")
    print("=" * 50)
    print(f"⏰ Demo started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    # Show features
    show_dashboard_features()

    # Test API if dashboard is running
    print("\n🧪 Testing Dashboard Connection...")
    test_dashboard_api()

    # Show demo queries
    generate_demo_queries()

    print("\n🚀 Getting Started")
    print("=" * 50)
    print("1. Start the dashboard:")
    print("   python start_dashboard.py")
    print()
    print("2. Open your browser:")
    print("   http://localhost:5000")
    print()
    print("3. Try the demo queries above!")
    print()
    print("4. Explore the features:")
    print("   - Real-time chat with AI")
    print("   - Tool usage visualization")
    print("   - System performance monitoring")
    print("   - Export conversation data")
    print()
    print("💡 Tips:")
    print("   - Use the typing indicator to see when AI is thinking")
    print("   - Check the tools section to see all available capabilities")
    print("   - Monitor system resources in real-time")
    print("   - Try different types of queries to see various tools in action")

if __name__ == "__main__":
    main()
