import asyncio
import os
from typing import Dict, List
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_openai import ChatOpenAI

from pydantic import SecretStr
from browser_use import Agent, Controller
from concurrent.futures import ThreadPoolExecutor

class BrowserUseAgent:
    def __init__(self):
        load_dotenv()
        self.api_key1 = os.getenv("GOOGLE_API_KEY")
        self.api_key = os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("GOOGLE_API_KEY is not set")

        self.controller = Controller()
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash",
            api_key=SecretStr(self.api_key1)
        )
        self.llm2 = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash-exp",
            api_key=SecretStr(self.api_key1)
        )
        self._executor = ThreadPoolExecutor(max_workers=1)

    async def run_search(self, task: str = "plan a trip from cairo to dubai"):
        try:
            print(self.controller.registry.get_prompt_description())
            agent = Agent(
                task=task,
                llm=self.llm,
                max_actions_per_step=5,
                page_extraction_llm=self.llm2,
                planner_llm=self.llm2,
                planner_interval=1,
            )

            history = await agent.run(max_steps=200)
            final_result = history.final_result()

            # Handle if final_result is None
            if final_result is None:
                final_result = "I was unable to complete the search successfully. Please try a different query or try again later."

            print(final_result)
            # Save the final result to a file
            try:
                with open("search_result.txt", "w") as f:
                    f.write(final_result)
            except Exception as e:
                print(f"Error saving result to file: {str(e)}")

            return final_result

        except Exception as e:
            error_message = f"An error occurred while processing your request: {str(e)}"
            print(error_message)
            return error_message

    def process_query(self, task):
        """
        Synchronous method that runs the async search in a separate thread with its own event loop
        """
        try:
            # Function to run in a separate thread with its own event loop
            def run_in_thread():
                # Create a new event loop for this thread
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                try:
                    # Run the async task in this thread's event loop
                    result = loop.run_until_complete(self.run_search(task))
                finally:
                    # Clean up the event loop
                    loop.close()
                    if result:
                        return result

            # Submit the task to the executor and get result
            future = self._executor.submit(run_in_thread)
            return future.result()

        except Exception as e:
            error_message = f"An error occurred while processing your request: {str(e)}"
            print(error_message)
            return error_message

if __name__ == "__main__":
    browser_agent = BrowserUseAgent()
    # Use the synchronous interface for testing
    result = browser_agent.process_query("""
        open onlinetexteditor.com to write text in then
        Generate an NDA contract for a software development project,
        the first party is a software development company named SD limited, and the second party is a client named John Doe,
        Then paste the NDA contract and the analysis results.
        Don't use SITE to generate the NDA contract.
        """)
    print(result)
