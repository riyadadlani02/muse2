#!/usr/bin/env python3
"""
Gemini Voice Agent CLI

This script provides a command-line interface for interacting with the Gemini Voice Agent.
It allows users to have voice conversations with Google's Gemini AI model.

Usage:
    python gemini_voice_cli.py [--api-key API_KEY] [--model MODEL_NAME] [--voice VOICE_NAME] [--prompt INITIAL_PROMPT]

Example:
    python gemini_voice_cli.py --model gemini-1.5-pro --voice Puck --prompt "You are a helpful assistant."
"""

import os
import argparse
import logging
from dotenv import load_dotenv

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Import the Gemini voice agent
try:
    from owl.utils.tools.gemini_voice_tool import (
        GeminiVoiceAgent,
        gemini_voice_conversation_tool,
        gemini_voice_command_tool
    )
except ImportError:
    logger.error("Failed to import Gemini voice tools. Make sure the package is installed correctly.")
    exit(1)

def main():
    """Main function to run the Gemini Voice Agent CLI."""
    # Load environment variables from .env file if it exists
    load_dotenv()

    # Parse command-line arguments
    parser = argparse.ArgumentParser(description="Gemini Voice Agent CLI")
    parser.add_argument("--api-key", help="Google Gemini API key (can also be set as GOOGLE_API_KEY environment variable)")
    parser.add_argument("--model", default="gemini-1.5-pro", help="Gemini model name")
    parser.add_argument("--voice", default="Puck", choices=["Puck", "Charon", "Kore", "Fenrir", "Aoede"],
                        help="Voice name for speech output")
    parser.add_argument("--prompt", help="Initial prompt to set context")
    parser.add_argument("--command", help="Single command to process (skips conversation mode)")
    parser.add_argument("--no-speak", action="store_true", help="Don't speak responses aloud")

    args = parser.parse_args()

    # Get API key from arguments or environment
    api_key = args.api_key or os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        logger.error("API key must be provided via --api-key or GOOGLE_API_KEY environment variable")
        exit(1)

    try:
        # Process a single command if provided
        if args.command:
            logger.info(f"Processing command: {args.command}")
            result = gemini_voice_command_tool(
                command=args.command,
                api_key=api_key,
                model_name=args.model,
                voice_name=args.voice,
                speak_response=not args.no_speak
            )

            if result["status"] == "success":
                print(f"\nCommand: {args.command}")
                print(f"Response: {result['response']}")
            else:
                logger.error(f"Error: {result['message']}")

        # Otherwise, start a conversation
        else:
            logger.info(f"Starting Gemini voice conversation with voice: {args.voice}")
            result = gemini_voice_conversation_tool(
                api_key=api_key,
                model_name=args.model,
                voice_name=args.voice,
                initial_prompt=args.prompt
            )

            if result["status"] == "error":
                logger.error(f"Error: {result['message']}")

    except KeyboardInterrupt:
        print("\nExiting Gemini Voice Agent CLI")
    except Exception as e:
        logger.exception(f"Unexpected error: {e}")

if __name__ == "__main__":
    main()
