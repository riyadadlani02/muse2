#!/usr/bin/env python3
"""
Simple test for the Fixed Improved LangGraph Application
"""

import asyncio
import sys
import os

# Add current directory to path
sys.path.insert(0, os.getcwd())

async def test_pizza_search():
    """Test pizza search functionality"""

    print("🍕 Testing Pizza Search with Fixed Improved LangGraph")
    print("=" * 55)

    try:
        from fixed_improved_langgraph import FixedImprovedLangGraphApp

        # Initialize the application
        print("🔄 Initializing application...")
        app = FixedImprovedLangGraphApp()

        # Test query
        query = "search for good pizza restaurants in Cairo"
        print(f"🔍 Query: {query}")
        print("🤔 Processing...")

        # Process the query
        result = await app.process_query(query)

        # Display results
        print(f"\n🤖 Response:")
        print(result['response'])

        print(f"\n📊 Analysis:")
        print(f"   • Intent: {result['intent']}")
        print(f"   • Confidence: {result['confidence']:.2f}")
        print(f"   • Tools used: {', '.join(result['tools_used'])}")
        print(f"   • Processing time: {result['processing_time']:.2f}s")
        print(f"   • Quality score: {result['quality_score']:.2f}")

        print(f"\n✅ Test completed successfully!")

    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_pizza_search())
