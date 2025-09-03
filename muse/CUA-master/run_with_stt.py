#!/usr/bin/env python3
# ========= Copyright 2023-2024 @ CAMEL-AI.org. All Rights Reserved. =========
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
# ========= Copyright 2023-2024 @ CAMEL-AI.org. All Rights Reserved. =========
import os
import time
import speech_recognition as sr
from dotenv import load_dotenv
from camel.models import ModelFactory
from camel.toolkits import (
    SearchToolkit,
    # VideoAnalysisToolkit,
    FileWriteToolkit,
    TerminalToolkit
)
from camel.types import ModelPlatformType, ModelType
from camel.logger import set_log_level

from owl.utils.tools.browser_use_tool import BrowserUseToolkit
from owl.utils import OwlRolePlaying, run_society
from owl.utils.tools.kitchen_tool import KitchenToolkit
from owl.utils.tools.language_tool import LanguageToolkit
from owl.utils.tools.rsvp_tool import RSVPToolkit
from owl.utils.tools.travel_tool import TravelToolkit
from owl.utils.tools.email_tool import EmailToolkit
from owl.utils.tools.teacher_tool import TeacherToolkit
load_dotenv()

set_log_level(level="DEBUG")


def record_audio():
    """
    Record audio from the microphone and convert it to text using speech recognition.

    Returns:
        str: The transcribed text from the audio recording
    """
    recognizer = sr.Recognizer()

    print("\033[92m" + "=" * 50)
    print("Recording will start in 3 seconds. Speak your question clearly.")
    print("=" * 50 + "\033[0m")

    # Countdown
    for i in range(3, 0, -1):
        print(f"\033[93mStarting in {i}...\033[0m")
        time.sleep(1)

    print("\033[91mRecording... (Speak now)\033[0m")

    with sr.Microphone() as source:
        # Adjust for ambient noise
        recognizer.adjust_for_ambient_noise(source, duration=1)

        try:
            # Record audio
            audio = recognizer.listen(source, timeout=10, phrase_time_limit=30)
            print("\033[92mRecording complete. Processing...\033[0m")

            # Convert speech to text
            text = recognizer.recognize_google(audio)

            print("\033[94m" + "=" * 50)
            print("Transcribed Text:")
            print(text)
            print("=" * 50 + "\033[0m")

            return text

        except sr.WaitTimeoutError:
            print("\033[91mNo speech detected. Please try again.\033[0m")
            return None
        except sr.UnknownValueError:
            print("\033[91mCould not understand audio. Please try again.\033[0m")
            return None
        except sr.RequestError as e:
            print(f"\033[91mError with the speech recognition service: {e}\033[0m")
            return None


def construct_society(question: str) -> OwlRolePlaying:
    r"""Construct a society of agents based on the given question.

    Args:
        question (str): The task or question to be addressed by the society.

    Returns:
        OwlRolePlaying: A configured society of agents ready to address the question.
    """

    # Create models for different components
    models = {
        "user": ModelFactory.create(
            model_platform=ModelPlatformType.OPENAI,
            model_type=ModelType.GPT_4O,
            model_config_dict={"temperature": 0.5},
        ),
        "assistant": ModelFactory.create(
            model_platform=ModelPlatformType.OPENAI,
            model_type=ModelType.GPT_4O,
            model_config_dict={"temperature": 0.7},
        ),
        "web": ModelFactory.create(
            model_platform=ModelPlatformType.OPENAI,
            model_type=ModelType.GPT_4O,
            model_config_dict={"temperature": 0},
        ),
        "web_gemini": ModelFactory.create(
            model_platform=ModelPlatformType.GEMINI,
            model_type=ModelType.GEMINI_2_0_FLASH,
            model_config_dict={"temperature": 0.6},
            api_key=os.getenv("GOOGLE_API_KEY"),
        ),
        "planning": ModelFactory.create(
            model_platform=ModelPlatformType.OPENAI,
            model_type=ModelType.GPT_4O_MINI,
            model_config_dict={"temperature": 0},
        ),
        "planning_gemini": ModelFactory.create(
            model_platform=ModelPlatformType.GEMINI,
            model_type=ModelType.GEMINI_2_0_FLASH_THINKING,
            model_config_dict={"temperature": 0.6},
            api_key=os.getenv("GOOGLE_API_KEY"),
        ),
        "document": ModelFactory.create(
            model_platform=ModelPlatformType.OPENAI,
            model_type=ModelType.GPT_4O_MINI,
            model_config_dict={"temperature": 0},
        ),
    }

    # Configure toolkits
    tools = [
        # *VideoAnalysisToolkit(model=models["video"]).get_tools(),
        # *AudioAnalysisToolkit().get_tools(),  # This requires OpenAI Key
        # *CodeExecutionToolkit(sandbox="subprocess", verbose=True).get_tools(),
        # # *ImageAnalysisToolkit(model=models["image"]).get_tools(),
        SearchToolkit().search_duckduckgo,
        # SearchToolkit().search_wiki,
        # # *DocumentProcessingToolkit(model=models["document"]).get_tools(),
        *KitchenToolkit().get_tools(),
        *TravelToolkit().get_tools(),
        *FileWriteToolkit(output_dir="./report").get_tools(),
        *BrowserUseToolkit().get_tools(),
        *EmailToolkit().get_tools(),
        *TeacherToolkit().get_tools(),
        *TerminalToolkit().get_tools(),
        *LanguageToolkit().get_tools(),
        *RSVPToolkit().get_tools(),
        *TravelToolkit().get_tools(),
    ]

    # Configure agent roles and parameters
    user_agent_kwargs = {"model": models["user"]}
    assistant_agent_kwargs = {"model": models["assistant"], "tools": tools}

    # Configure task parameters
    task_kwargs = {
        "task_prompt": question,
        "with_task_specify": False,
    }

    # Create and return the society
    society = OwlRolePlaying(
        **task_kwargs,
        user_role_name="user",
        user_agent_kwargs=user_agent_kwargs,
        assistant_role_name="assistant",
        assistant_agent_kwargs=assistant_agent_kwargs,
    )

    return society


def main():
    r"""Main function to run the OWL system with speech-to-text input."""

    print("\033[95m" + "=" * 70)
    print("OWL System with Speech-to-Text")
    print("Speak your question or task after the countdown")
    print("=" * 70 + "\033[0m")

    # Record audio and convert to text
    question = record_audio()

    # If speech recognition failed, use a default question or exit
    if not question:
        print("\033[93mSpeech recognition failed. Would you like to:")
        print("1. Try again")
        print("2. Enter text manually")
        print("3. Use a default example question")
        print("4. Exit\033[0m")

        choice = input("Enter your choice (1-4): ")

        if choice == "1":
            question = record_audio()
            if not question:
                print("\033[91mSpeech recognition failed again. Exiting...\033[0m")
                return
        elif choice == "2":
            question = input("\033[93mPlease type your question: \033[0m")
        elif choice == "3":
            # Example research question
            question = """
I want you to automate my weekly meal planning and grocery shopping. Your workflow should:

Analyze my past grocery orders and dietary preferences (e.g., 'Low-carb, Indian cuisine').
Generate a well-balanced meal plan for the week.
Automatically order groceries from my preferred online stores.
Check real-time availability of items and suggest replacements if something is out of stock.
Manage my food delivery schedules and keep me updated on the status.
Here's a sample of my past grocery orders:

Proteins: Chicken breast, Salmon fillet, Paneer, Eggs, Tofu
Vegetables: Spinach, Bell peppers, Cauliflower, Zucchini, Broccoli
Fruits: Avocados, Blueberries, Apples, Bananas, Mangoes
Dairy & Alternatives: Greek yogurt, Almond milk, Cheddar cheese
Grains & Legumes: Quinoa, Brown rice, Whole wheat flour, Lentils, Chickpeas
Pantry Staples: Olive oil, Ghee, Cumin seeds, Turmeric, Garam masala, Coconut milk
Snacks: Dark chocolate, Mixed nuts, Protein bars
Ensure the entire process runs smoothly without requiring manual intervention, while keeping my preferences and budget in mind.
Create a plan and store it in a file called meal_plan.md and open it in the browser
"""
            print("\033[93mUsing default example question.\033[0m")
        else:
            print("\033[91mExiting...\033[0m")
            return

    print("\033[95mProcessing your question...\033[0m")

    # Construct and run the society
    # question += """
    # My diet is low-carb, Indian cuisine
    # my weekly grocery list is
    # 1. Chicken breast
    # 2. Salmon fillet
    # 3. Paneer
    # 4. Eggs
    # 5. Tofu
    # 6. Spinach
    # 7. Bell peppers
    # I only order from instacart
    # the current date is 15/3/2025
    # save the report for md file
    # send an email with the resutls to drtechasriya02@gmail.com
    # """
    society = construct_society(question)
    answer, chat_history, token_count = run_society(society)

    # Output the result
    print(f"\033[94mAnswer: {answer}\033[0m")


if __name__ == "__main__":
    main()
