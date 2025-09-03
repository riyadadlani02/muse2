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
import json
import time
import re
from typing import Literal
from anthropic import BaseModel
import speech_recognition as sr
from dotenv import load_dotenv
from camel.models import ModelFactory
from camel.types import ModelPlatformType, ModelType
from camel.logger import set_log_level
from camel.agents import ChatAgent
from gtts import gTTS
# Replace playsound3 with pygame
import pygame
# from owl.utils.tools.browser_use_tool import BrowserUseToolkit
# from owl.utils.tools.kitchen_tool import KitchenToolkit
from owl.utils.tools.teacher_tool import TeacherToolkit
from owl.utils.tools.travel_tool import TravelToolkit
from owl.utils.tools.email_tool import EmailToolkit
from owl.utils.tools.language_tool import LanguageToolkit
from owl.utils.tools.rsvp_tool import RSVPToolkit
load_dotenv()

set_log_level(level="DEBUG")
class response_format(BaseModel):
    response: str
    language: Literal["en", "hi", "ta", "te","ar","de","fr","es","it","ja","ko","pt","ru","tr","zh"]
    class Config:
        extra = "forbid"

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

def play_audio(file_path):
    """
    Play an audio file using pygame

    Args:
        file_path (str): Path to the audio file
    """
    # Initialize pygame mixer
    pygame.mixer.init()
    pygame.mixer.music.load(file_path)
    pygame.mixer.music.play()

    # Wait for the audio to finish playing
    while pygame.mixer.music.get_busy():
        pygame.time.Clock().tick(10)

def clean_text_for_speech(text):
    """
    Clean text from markdown, HTML tags, and other non-pleasing elements for audio conversion.

    Args:
        text (str): The text to clean

    Returns:
        str: Cleaned text suitable for audio conversion
    """
    # Remove markdown headers (# Header)
    text = re.sub(r'#+\s+', '', text)

    # Remove markdown formatting (**, *, __, _, ~~)
    text = re.sub(r'\*\*(.+?)\*\*', r'\1', text)  # Bold
    text = re.sub(r'\*(.+?)\*', r'\1', text)      # Italic
    text = re.sub(r'__(.+?)__', r'\1', text)      # Bold
    text = re.sub(r'_(.+?)_', r'\1', text)        # Italic
    text = re.sub(r'~~(.+?)~~', r'\1', text)      # Strikethrough

    # Remove markdown links [text](url)
    text = re.sub(r'\[(.+?)\]\(.+?\)', r'\1', text)

    # Remove HTML tags
    text = re.sub(r'<[^>]+>', '', text)

    # Remove code blocks and inline code
    text = re.sub(r'```.*?```', '', text, flags=re.DOTALL)
    text = re.sub(r'`(.+?)`', r'\1', text)

    # Remove special characters often used in markdown
    text = text.replace('>', '')

    # Remove extra whitespace, newlines and tabs
    text = re.sub(r'\s+', ' ', text)

    # Remove any remaining special characters that might not sound good in speech
    text = re.sub(r'[^\w\s.,?!:;-]', '', text)

    return text.strip()

def main():
    agent = ChatAgent(
        model=ModelFactory.create(
            model_platform=ModelPlatformType.OPENAI,
            model_type=ModelType.GPT_4O_MINI,
            model_config_dict={"temperature": 0.5},
        ),
        tools=[
            *TeacherToolkit().get_tools(),
            *EmailToolkit().get_tools(),
            *LanguageToolkit().get_tools(),
            *RSVPToolkit().get_tools(),
            *TravelToolkit().get_tools(),
        ],
    )
    while True:
        # Replace audio recording with text input
        print("\nEnter your message (type 'exit' to quit):")
        input_message = input("> ")
        
        if input_message.lower() == "exit":
            break
            
        response = agent.step(
            input_message=f"""{input_message}
            """,
            response_format=response_format,
        )
        print(response.msgs[0].content)
        response_data = json.loads(response.msgs[0].content)
        response_text = response_data["response"]
        response_language = response_data["language"]

        # Clean the text before converting to audio
        clean_response = clean_text_for_speech(response_text)
        print("\nCleaned text for speech:")
        print(clean_response)

        # convert the response to audio
        tts = gTTS(text=clean_response, lang=response_language)
        tts.save("response.mp3")
        # Use pygame to play the audio instead of playsound
        play_audio("response.mp3")

if __name__ == "__main__":
    main()
