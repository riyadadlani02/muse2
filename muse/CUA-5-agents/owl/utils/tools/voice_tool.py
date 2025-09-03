import asyncio
import os
import json

from pynput import keyboard
from openai_realtime_client import RealtimeClient, AudioHandler, InputHandler, TurnDetectionMode
from llama_index.core.tools import FunctionTool
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class VoiceAgent:
    """A voice interaction agent using OpenAI's Realtime API."""

    def __init__(self):
        """Initialize the VoiceAgent."""
        self.audio_handler = None
        self.input_handler = None
        self.client = None
        self.running_task = None
        self.loop = None

    async def _setup_voice_client(self, instructions: str):
        """Set up the voice client with the given instructions."""
        self.audio_handler = AudioHandler()
        self.input_handler = InputHandler()
        self.input_handler.loop = asyncio.get_running_loop()

        self.client = RealtimeClient(
            api_key=os.environ.get("OPENAI_API_KEY"),
            on_text_delta=lambda text: print(f"\nAssistant: {text}", end="", flush=True),
            on_audio_delta=lambda audio: self.audio_handler.play_audio(audio),
            on_interrupt=lambda: self.audio_handler.stop_playback_immediately(),
            turn_detection_mode=TurnDetectionMode.SERVER_VAD,
            instructions=instructions
        )

        # Start keyboard listener in a separate thread
        listener = keyboard.Listener(on_press=self.input_handler.on_press)
        listener.start()

        await self.client.connect()
        return self.client

    async def _cleanup(self):
        """Clean up resources."""
        if self.audio_handler:
            self.audio_handler.stop_streaming()
            self.audio_handler.cleanup()
        if self.client:
            await self.client.close()

    async def _run_voice_session(self, instructions: str):
        """Run the voice session with the given instructions."""
        try:
            client = await self._setup_voice_client(instructions)
            message_handler = asyncio.create_task(client.handle_messages())

            print("Connected to OpenAI Realtime API!")
            print("Audio streaming will start automatically.")
            print("Press 'q' to quit")
            print("")

            # Start continuous audio streaming
            streaming_task = asyncio.create_task(self.audio_handler.start_streaming(client))

            # Simple input loop for quit command
            while True:
                command, _ = await self.input_handler.command_queue.get()
                if command == 'q':
                    break

        except Exception as e:
            print(f"Error: {e}")
        finally:
            await self._cleanup()

def voice_tool(action: str, role_description: str = None) -> str:
    """
    Interact with a voice assistant using OpenAI's Realtime API.

    Args:
        action (str): The action to perform. Must be one of: 'start', 'stop', 'quiz_master', 'custom'.
        role_description (str, optional): A description of the assistant's role and behavior.
                                         Required when action is 'start' or 'custom'.

    Returns:
        str: A JSON string with the result of the operation

    Examples:
        >>> voice_tool('quiz_master')  # Start a quiz master voice session
        >>> voice_tool('custom', 'You are a helpful coding assistant')  # Start a custom voice assistant
        >>> voice_tool('stop')  # Stop the current voice session
    """
    # Create a singleton voice agent if it doesn't exist
    if not hasattr(voice_tool, '_agent'):
        voice_tool._agent = VoiceAgent()

    agent = voice_tool._agent

    # Handle the stop action first (doesn't require role_description)
    if action == 'stop':
        try:
            if agent.running_task and not agent.running_task.done():
                agent.running_task.cancel()
                return json.dumps({
                    "status": "success",
                    "message": "Voice session stopped successfully."
                })
            else:
                return json.dumps({
                    "status": "warning",
                    "message": "No active voice session to stop."
                })
        except Exception as e:
            return json.dumps({
                "status": "error",
                "message": f"An error occurred while stopping the voice session: {str(e)}"
            })

    # For other actions, prepare the instructions
    instructions = ""
    if action == 'quiz_master':
        instructions = """
        You are a quiz master, designed to do MCQ questions to test the user's knowledge in any subject.
        You should ask the user which subject they want to be quizzed on.
        """
    elif action == 'start' or action == 'custom':
        if not role_description:
            return json.dumps({
                "status": "error",
                "message": "role_description is required for 'start' or 'custom' actions."
            })
        instructions = role_description
    else:
        return json.dumps({
            "status": "error",
            "message": f"Invalid action: {action}. Must be one of: 'start', 'stop', 'quiz_master', 'custom'."
        })

    # Start the voice session
    try:
        # Create a new event loop for the async task if needed
        if agent.loop is None or agent.loop.is_closed():
            agent.loop = asyncio.new_event_loop()
            asyncio.set_event_loop(agent.loop)

        # Run the voice session in the background
        agent.running_task = agent.loop.create_task(agent._run_voice_session(instructions))

        return json.dumps({
            "status": "success",
            "message": f"Voice session started with '{action}' mode. Audio streaming will start automatically. Press 'q' to quit."
        })
    except Exception as e:
        return json.dumps({
            "status": "error",
            "message": f"An error occurred while starting the voice session: {str(e)}"
        })

# Create the function tool
voice_tool_instance = FunctionTool(voice_tool)

def test_voice_tool():
    """Test the voice_tool functionality."""
    # Test quiz master
    print("Testing quiz master...")
    result = voice_tool('quiz_master')
    print(f"Result: {result}")

    # Wait for user to interact with the quiz master
    input("Press Enter to stop the voice session...")

    # Test stopping the session
    stop_result = voice_tool('stop')
    print(f"Stop result: {stop_result}")

    # Test custom assistant
    print("Testing custom assistant...")
    custom_result = voice_tool('custom', 'You are a helpful coding assistant that explains programming concepts.')
    print(f"Custom result: {custom_result}")

    # Wait for user to interact with the custom assistant
    input("Press Enter to stop the voice session...")

    # Test stopping the session again
    stop_result = voice_tool('stop')
    print(f"Stop result: {stop_result}")

def main():
    """Main function to test the voice tool."""
    test_voice_tool()

if __name__ == "__main__":
    main()
