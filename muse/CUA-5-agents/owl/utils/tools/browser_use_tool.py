from camel.toolkits import FunctionTool
from typing import List
import json
from dotenv import load_dotenv

# Import the BrowserUseAgent
from owl.utils.tools.broswer_use import BrowserUseAgent

# Load environment variables
load_dotenv()

class BrowserUseToolkit:
    """A toolkit for browser automation using the BrowserUse library."""

    def __init__(self, google_api_key=None):
        """Initialize the BrowserUseToolkit with API credentials."""
        try:
            print("BrowserUseToolkit initialized successfully")
        except ValueError as e:
            print(f"Warning: {e}")
            print("BrowserUseToolkit will not be available")

    def web_search(self, query: str) -> str:
        """
        Perform a web search using browser automation.

        Args:
            query (str): The search query or task to perform using the browser

        Returns:
            str: The results of the web search or browser task
        """

        try:
            result = BrowserUseAgent().process_query(query)
            return json.dumps({
                "result": result
            })
        except Exception as e:
            return json.dumps({
                "error": f"An error occurred while processing your request: {str(e)}"
            })

    def web_task(self, task: str) -> str:
        """
        Perform a complex web task using browser automation.

        Args:
            task (str): A detailed description of the task to perform using the browser

        Returns:
            str: The results of the web task
        """
        if not BrowserUseAgent():
            return json.dumps({
                "error": "BrowserUseAgent is not available. Please check your Google API key."
            })

        try:
            result = BrowserUseAgent().process_query(task)
            return json.dumps({
                "result": result
            })
        except Exception as e:
            return json.dumps({
                "error": f"An error occurred while processing your request: {str(e)}"
            })

    def get_tools(self) -> List[FunctionTool]:
        """
        Returns a list of all browser use tools.

        Returns:
            List[FunctionTool]: A list of browser-related function tools.
        """
        return [
            FunctionTool(self.web_search),
            FunctionTool(self.web_task)
        ]

# Create individual function tools for direct use
try:
    browser_toolkit = BrowserUseToolkit()
    # Browser tools
    web_search_tool = FunctionTool(browser_toolkit.web_search)
    web_task_tool = FunctionTool(browser_toolkit.web_task)
except Exception as e:
    print(f"Warning: {e}")
    print("Browser tools will not be available.")
    web_search_tool = None
    web_task_tool = None

def test_browser_toolkit():
    """Test the BrowserUseToolkit functionality."""
    toolkit = BrowserUseToolkit()

    # Test web search
    print("Testing web search...")
    search_result = toolkit.web_search("What is the weather in New York?")
    print(f"Search result: {search_result}")

    # Test web task
    print("Testing web task...")
    task_result = toolkit.web_task("Go to wikipedia.org and search for 'artificial intelligence', then summarize the first paragraph")
    print(f"Task result: {task_result}")

def main():
    """Main function to test the BrowserUseToolkit."""
    test_browser_toolkit()

if __name__ == "__main__":
    main()
