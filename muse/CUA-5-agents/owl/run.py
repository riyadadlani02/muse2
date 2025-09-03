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
from dotenv import load_dotenv
from camel.models import ModelFactory
from camel.toolkits import (
    AudioAnalysisToolkit,
    CodeExecutionToolkit,
    ExcelToolkit,
    ImageAnalysisToolkit,
    SearchToolkit,
    # VideoAnalysisToolkit,
    BrowserToolkit as WebToolkit,
    FileWriteToolkit,
)
from camel.types import ModelPlatformType, ModelType
from camel.logger import set_log_level

from owl.utils.tools.browser_use_tool import BrowserUseToolkit
from utils import OwlRolePlaying, run_society
from utils.tools.kitchen_tool import KitchenToolkit
from utils.tools.travel_tool import TravelToolkit
load_dotenv()

set_log_level(level="DEBUG")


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
        # # SearchToolkit().search_google,  # Comment this out if you don't have google search
        # SearchToolkit().search_wiki,
        # *ExcelToolkit().get_tools(),
        # # *DocumentProcessingToolkit(model=models["document"]).get_tools(),
        *KitchenToolkit().get_tools(),
        # *TravelToolkit().get_tools(),
        *FileWriteToolkit(output_dir="./kitchen").get_tools(),
        # *WebToolkit(
        #     headless=False,  # Set to True for headless mode (e.g., on remote servers)
        #     web_agent_model=models["web_gemini"],
        #     planning_agent_model=models["planning_gemini"],
        # ).get_tools(),
        *BrowserUseToolkit().get_tools(),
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
    r"""Main function to run the OWL system with an example question."""
    # Example research question
    question = """
I want you to automate my weekly meal planning and grocery shopping. Your workflow should:

Analyze my past grocery orders and dietary preferences (e.g., 'Low-carb, Indian cuisine').
Generate a well-balanced meal plan for the week.
Automatically order groceries from my preferred online stores.
Check real-time availability of items and suggest replacements if something is out of stock.
Manage my food delivery schedules and keep me updated on the status.
Here’s a sample of my past grocery orders:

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
    # Construct and run the society
    society = construct_society(question)
    answer, chat_history, token_count = run_society(society)

    # Output the result
    print(f"\033[94mAnswer: {answer}\033[0m")


if __name__ == "__main__":
    main()
