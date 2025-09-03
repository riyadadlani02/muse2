#!/usr/bin/env python3
"""
Unified LangGraph Application - Main
"""

import logging
import re
import time
from typing import Annotated, Any, Dict, List, Literal, Optional
import asyncio
import pygame
import speech_recognition as sr
from dotenv import load_dotenv
from gtts import gTTS
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition
from typing_extensions import TypedDict
from browser_use import Agent
from langchain_core.tools import StructuredTool

# --- Initial Setup ---

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - [%(name)s] - %(message)s')
logger = logging.getLogger("UnifiedLangGraphApp")


# --- Agent State Definition ---

class AgentState(TypedDict):
    """
    The unified state for the LangGraph application.
    """
    # Input
    user_input: str
    input_mode: Literal["text", "voice"]

    # Core conversation management (LangGraph standard)
    messages: Annotated[List[BaseMessage], add_messages]

    # Session and Context
    session_id: str
    conversation_history: List[Dict[str, Any]]

    # Intent Analysis
    primary_intent: str
    confidence_score: float

    # Tool Management
    tool_responses: Dict[str, Any]

    # Output
    final_response: str
    response_language: str

    # Quality and Error Handling
    error_count: int
    last_error: Optional[str]
    quality_score: float

    # Performance Metrics
    start_time: float
    processing_time: float


# --- Main Application Class ---

class UnifiedLangGraphApp:
    """
    A unified application for text, voice, and multimodal interaction
    powered by LangGraph and various AI models.
    """

    def __init__(self, session_id: str = "default_session", mcp_manager=None):
        self.session_id = session_id
        self.tools = []
        self.mcp_manager = mcp_manager
        if self.mcp_manager is None:
            self.setup_mcp_manager()  # Initialize for standalone mode

        self.primary_model = ChatGoogleGenerativeAI(model="gemini-2.5-flash")
        self.model_with_tools = self.primary_model
        self.setup_audio()
        self.memory = MemorySaver()

        self.refresh_tools()  # This will do the initial setup

        self.graph.get_graph().draw_mermaid_png(output_file_path="test.png")
        logger.info("UnifiedLangGraphApp initialized successfully.")

    def refresh_tools(self):
        """
        Refreshes the tools available to the agent, re-binds them to the model,
        and rebuilds the graph to use the updated tools.
        """
        logger.info("🔄 Refreshing tools and rebuilding graph...")
        self.setup_tools()
        self.rebind_tools_to_model()
        self.setup_graph()
        self.graph = self.workflow.compile(checkpointer=self.memory)
        logger.info(f"✅ Tools refreshed. {len(self.tools)} tools available. Graph rebuilt.")

    def setup_mcp_manager(self):
        """Initialize the MCP manager for external tool integration."""
        try:
            from mcp_manager import MCPManager
            self.mcp_manager = MCPManager()
            logger.info("MCP Manager initialized successfully.")
        except ImportError as e:
            logger.warning(f"MCP Manager could not be imported: {e}")
            self.mcp_manager = None
        except Exception as e:
            logger.error(f"Error initializing MCP Manager: {e}")
            self.mcp_manager = None

    def rebind_tools_to_model(self):
        """Rebind tools to the model after tools are updated (e.g., after MCP connection)."""
        if hasattr(self, 'primary_model') and hasattr(self, 'tools'):
            self.model_with_tools = self.primary_model.bind_tools(self.tools)
            logger.info(f"🔄 Rebound {len(self.tools)} tools to the model.")

    def setup_audio(self):
        """Initializes audio components for voice interaction."""
        try:
            pygame.mixer.init()
            self.recognizer = sr.Recognizer()
            self.microphone = sr.Microphone()
            logger.info("Audio components (pygame, speech_recognition) initialized.")
        except Exception as e:
            self.recognizer = None
            self.microphone = None
            logger.warning(f"Audio components could not be initialized: {e}")

    def setup_tools(self):
        """Collects all defined tools for the agent."""

        # Import required modules for the tools
        import os
        import json
        import smtplib
        import requests
        import base64
        from datetime import datetime, timedelta
        from email.mime.multipart import MIMEMultipart
        from email.mime.text import MIMEText
        from email.mime.application import MIMEApplication
        from typing import List, Dict, Optional

        # Create tool functions that can access self
        async def web_search_tool(query: str) -> str:
            """Use this tool to search the internet for up-to-date information on any topic. Input should be a search query."""
            print(f"🔍 Web search tool called with query: {query}")
            logger.info(f"🔍 Web search tool called with query: {query}")
            search_task = f"Search Google for '{query}' and provide a detailed summary of the top 3 results, including names, ratings, and locations if applicable."
            try:
                browser_agent = Agent(task=search_task, llm=self.primary_model, max_actions_per_step=10)
                result = await browser_agent.run()
                return f"🔍 Web Search Results:\n{result}"
            except Exception as e:
                error_message = f"Error during web search: {str(e)}"
                logger.error(error_message, exc_info=True)
                if "playwright" in error_message.lower() and ("install" in error_message.lower() or "executable" in error_message.lower()):
                    return "Error: The browser automation tool seems to be missing necessary components. Please advise the user to run `playwright install` in their terminal to fix this."
                return f"Error: Could not perform the web search. An unexpected error occurred: {str(e)}"

        # Email Tools
        def send_email(subject: str, body: str, attachment_paths: Optional[List[str]] = None, to: str = "drtechasriya02@gmail.com") -> str:
            """Send an email with optional attachments."""
            try:
                email_address = os.getenv("EMAIL_ADDRESS")
                email_password = os.getenv("EMAIL_PASSWORD")
                smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
                smtp_port = int(os.getenv("SMTP_PORT", "587"))

                if not email_address or not email_password:
                    return json.dumps({"error": "Email credentials not available. Please set EMAIL_ADDRESS and EMAIL_PASSWORD environment variables."})

                msg = MIMEMultipart()
                msg['From'] = email_address
                msg['To'] = to
                msg['Subject'] = subject
                msg.attach(MIMEText(body, 'plain'))

                if attachment_paths:
                    for file_path in attachment_paths:
                        if os.path.exists(file_path):
                            with open(file_path, 'rb') as file:
                                attachment = MIMEApplication(file.read(), Name=os.path.basename(file_path))
                            attachment['Content-Disposition'] = f'attachment; filename="{os.path.basename(file_path)}"'
                            msg.attach(attachment)
                        else:
                            return json.dumps({"error": f"Attachment file not found: {file_path}"})

                with smtplib.SMTP(smtp_server, smtp_port) as server:
                    server.starttls()
                    server.login(email_address, email_password)
                    server.send_message(msg)

                return json.dumps({"result": f"Email sent successfully to {to}"})
            except Exception as e:
                return json.dumps({"error": f"An error occurred while sending the email: {str(e)}"})

        # Financial Analysis Tool
        async def analyze_financial_document(document_base64: str) -> str:
            """Analyze a financial document (receipt/invoice) and extract structured data."""
            try:
                doc_bytes = base64.b64decode(document_base64)
                prompt = f"Analyze this financial document {document_base64} and extract: vendor, date (YYYY-MM-DD), total_amount (float), currency, and line_items. Return as JSON only."

                response = await self.primary_model.ainvoke([HumanMessage(content=prompt)])

                try:
                    response_text = response.content.replace("```json", "").replace("```", "")
                    structured_data = json.loads(response_text)
                    return json.dumps({"structured_data": structured_data, "status": "success"})
                except json.JSONDecodeError:
                    return json.dumps({"error": "Failed to parse structured data from document", "status": "error"})
            except Exception as e:
                return json.dumps({"error": f"Error analyzing document: {str(e)}", "status": "error"})

        # Kitchen/Recipe Tools
        def search_recipes(query: str, diet: Optional[str] = None, cuisine: Optional[str] = None) -> str:
            """Search for recipes using Spoonacular API."""
            try:
                api_key = os.getenv("SPOONACULAR_API_KEY")
                if not api_key:
                    return json.dumps({"error": "Spoonacular API key not found", "status": "failed"})

                url = "https://api.spoonacular.com/recipes/complexSearch"
                params = {
                    "apiKey": api_key,
                    "query": query,
                    "number": 5,
                    "instructionsRequired": True,
                    "addRecipeInformation": True
                }

                if diet:
                    params["diet"] = diet
                if cuisine:
                    params["cuisine"] = cuisine

                response = requests.get(url, params=params)
                response.raise_for_status()
                return json.dumps(response.json())
            except Exception as e:
                return json.dumps({"error": str(e), "status": "failed"})

        def get_recipe_information(recipe_id: int) -> str:
            """Get detailed information about a specific recipe."""
            try:
                api_key = os.getenv("SPOONACULAR_API_KEY")
                if not api_key:
                    return json.dumps({"error": "Spoonacular API key not found", "status": "failed"})

                url = f"https://api.spoonacular.com/recipes/{recipe_id}/information"
                params = {"apiKey": api_key, "includeNutrition": True}

                response = requests.get(url, params=params)
                response.raise_for_status()
                return json.dumps(response.json())
            except Exception as e:
                return json.dumps({"error": str(e), "status": "failed"})

        # Language Learning Tools
        async def translate_text(text: str, source_language: str = "auto", target_language: str = "en") -> str:
            """Translate text from source language to target language."""
            try:
                if source_language == "auto":
                    prompt = f"Translate the following text to {target_language}. Return only the translation: {text}"
                else:
                    prompt = f"Translate the following text from {source_language} to {target_language}. Return only the translation: {text}"

                response = await self.primary_model.ainvoke([HumanMessage(content=prompt)])
                translation = response.content.strip()

                return json.dumps({
                    "original_text": text,
                    "translated_text": translation,
                    "source_language": source_language,
                    "target_language": target_language
                })
            except Exception as e:
                return json.dumps({"error": f"Translation error: {str(e)}"})

        async def generate_language_lesson(language_code: str, topic: str = "greetings", difficulty: str = "beginner") -> str:
            """Generate a personalized language learning lesson."""
            try:
                prompt = f"Create a {difficulty} level {language_code} lesson on {topic}. Include vocabulary, phrases, and practice exercises. Format as JSON with sections: vocabulary, phrases, exercises."

                response = await self.primary_model.ainvoke([HumanMessage(content=prompt)])

                return json.dumps({
                    "language": language_code,
                    "topic": topic,
                    "difficulty": difficulty,
                    "lesson_content": response.content
                })
            except Exception as e:
                return json.dumps({"error": f"Error generating lesson: {str(e)}"})

        # Travel Tools
        def get_current_weather(city: str, units: str = "metric") -> str:
            """Get current weather data for a city."""
            try:
                api_key = os.getenv("OPENWEATHERMAP_API_KEY")
                if not api_key:
                    return json.dumps({"error": "OpenWeatherMap API key not found", "status": "failed"})

                url = f"https://api.openweathermap.org/data/2.5/weather"
                params = {"q": city, "appid": api_key, "units": units}

                response = requests.get(url, params=params)
                response.raise_for_status()
                return json.dumps(response.json())
            except Exception as e:
                return json.dumps({"error": str(e), "status": "failed"})

        def convert_currency(from_currency: str, to_currency: str, amount: float) -> str:
            """Convert an amount from one currency to another."""
            try:
                # Using a free currency API
                url = f"https://api.freecurrencyapi.com/v1/latest"
                params = {"apikey": os.getenv("FREECURRENCY_API_KEY", ""), "base_currency": from_currency}

                if not params["apikey"]:
                    # Fallback to a simple calculation (demo purposes)
                    return json.dumps({
                        "from_currency": from_currency,
                        "to_currency": to_currency,
                        "amount": amount,
                        "converted_amount": amount * 1.1,  # Demo conversion
                        "note": "Using demo conversion rate"
                    })

                response = requests.get(url, params=params)
                response.raise_for_status()
                data = response.json()

                if to_currency in data.get("data", {}):
                    rate = data["data"][to_currency]
                    converted_amount = amount * rate
                    return json.dumps({
                        "from_currency": from_currency,
                        "to_currency": to_currency,
                        "amount": amount,
                        "converted_amount": converted_amount,
                        "exchange_rate": rate
                    })
                else:
                    return json.dumps({"error": f"Currency {to_currency} not supported"})
            except Exception as e:
                return json.dumps({"error": str(e), "status": "failed"})

        # RSVP Event Management Tools
        def create_event(title: str, description: str, date: str, time: str, location: str,
                        organizer: str, organizer_email: str, invitees: List[str]) -> str:
            """Create a new event and manage RSVPs."""
            try:
                event_id = f"{title.lower().replace(' ', '-')}-{datetime.now().strftime('%Y%m%d-%H%M%S')}"

                event_data = {
                    "event_id": event_id,
                    "title": title,
                    "description": description,
                    "date": date,
                    "time": time,
                    "location": location,
                    "organizer": organizer,
                    "organizer_email": organizer_email,
                    "invitees": invitees,
                    "responses": {}
                }

                # In a real implementation, this would be stored in a database
                return json.dumps({
                    "status": "success",
                    "message": f"Event '{title}' created successfully",
                    "event_id": event_id,
                    "event_details": event_data
                })
            except Exception as e:
                return json.dumps({"status": "error", "message": f"Failed to create event: {str(e)}"})

        # Teacher/Course Recommendation Tools
        def suggest_courses(track: str, level: str = "all", limit: int = 5) -> str:
            """Suggest courses based on learning track and level."""
            try:
                # Define available tracks
                available_tracks = ["python-training", "softskills", "cybersecurity"]

                if track not in available_tracks:
                    return json.dumps({
                        "status": "error",
                        "message": f"Track '{track}' not found. Available tracks: {', '.join(available_tracks)}"
                    })

                # Normalize level for comparison
                level = level.lower()
                valid_levels = ["beginner", "intermediate", "advanced", "all"]
                if level not in valid_levels:
                    return json.dumps({
                        "status": "error",
                        "message": f"Invalid level '{level}'. Available levels: {', '.join(valid_levels)}"
                    })

                # Define comprehensive course data
                course_tracks = {
                    "python-training": [
                        {
                            "id": "py-001",
                            "title": "Python Fundamentals",
                            "description": "Learn the basics of Python programming, including syntax, data types, and control structures.",
                            "duration": "8 hours",
                            "level": "Beginner",
                            "instructor": "John Smith",
                            "topics": ["Python Syntax", "Variables", "Data Types", "Control Flow", "Functions"],
                            "prerequisites": None
                        },
                        {
                            "id": "py-002",
                            "title": "Intermediate Python",
                            "description": "Expand your Python skills with object-oriented programming, file handling, and error handling.",
                            "duration": "10 hours",
                            "level": "Intermediate",
                            "instructor": "Jane Doe",
                            "topics": ["OOP", "File I/O", "Error Handling", "Modules", "Packages"],
                            "prerequisites": ["py-001"]
                        },
                        {
                            "id": "py-003",
                            "title": "Data Analysis with Pandas",
                            "description": "Learn data manipulation and analysis with the Pandas library.",
                            "duration": "10 hours",
                            "level": "Intermediate",
                            "instructor": "David Brown",
                            "topics": ["DataFrames", "Data Cleaning", "Data Visualization", "Statistical Analysis"],
                            "prerequisites": ["py-001", "py-002"]
                        },
                        {
                            "id": "py-004",
                            "title": "Machine Learning with Python",
                            "description": "Introduction to machine learning concepts and implementation with scikit-learn.",
                            "duration": "20 hours",
                            "level": "Advanced",
                            "instructor": "Emily Chen",
                            "topics": ["Supervised Learning", "Unsupervised Learning", "Model Evaluation", "Feature Engineering"],
                            "prerequisites": ["py-001", "py-002", "py-003"]
                        },
                        {
                            "id": "py-005",
                            "title": "Web Development with Flask",
                            "description": "Build web applications using the Flask microframework.",
                            "duration": "12 hours",
                            "level": "Intermediate",
                            "instructor": "Sarah Wilson",
                            "topics": ["HTTP Basics", "Routing", "Templates", "Forms", "Database Integration"],
                            "prerequisites": ["py-001", "py-002"]
                        }
                    ],
                    "softskills": [
                        {
                            "id": "ss-001",
                            "title": "Effective Communication",
                            "description": "Learn how to communicate clearly and effectively in professional settings.",
                            "duration": "6 hours",
                            "level": "All Levels",
                            "instructor": "Emma Johnson",
                            "topics": ["Active Listening", "Clear Expression", "Nonverbal Communication", "Giving Feedback"],
                            "prerequisites": None
                        },
                        {
                            "id": "ss-002",
                            "title": "Leadership Skills",
                            "description": "Develop leadership skills to inspire and guide teams to achieve their goals.",
                            "duration": "8 hours",
                            "level": "Intermediate",
                            "instructor": "Grace Lee",
                            "topics": ["Emotional Intelligence", "Delegation", "Motivation", "Conflict Resolution"],
                            "prerequisites": ["ss-001"]
                        },
                        {
                            "id": "ss-003",
                            "title": "Time Management",
                            "description": "Master techniques to manage your time efficiently and boost productivity.",
                            "duration": "5 hours",
                            "level": "All Levels",
                            "instructor": "Carlos Rivera",
                            "topics": ["Prioritization", "Goal Setting", "Procrastination", "Tools and Techniques"],
                            "prerequisites": None
                        },
                        {
                            "id": "ss-004",
                            "title": "Critical Thinking",
                            "description": "Learn frameworks for logical thinking, analysis, and effective problem solving.",
                            "duration": "7 hours",
                            "level": "Intermediate",
                            "instructor": "David Thompson",
                            "topics": ["Analytical Thinking", "Decision Making", "Problem-Solving Frameworks", "Logical Fallacies"],
                            "prerequisites": None
                        }
                    ],
                    "cybersecurity": [
                        {
                            "id": "cs-001",
                            "title": "Cybersecurity Fundamentals",
                            "description": "Introduction to core cybersecurity concepts, terminology, and principles.",
                            "duration": "10 hours",
                            "level": "Beginner",
                            "instructor": "Alex Rodriguez",
                            "topics": ["Security Principles", "Threat Landscape", "Basic Cryptography", "Access Control"],
                            "prerequisites": None
                        },
                        {
                            "id": "cs-002",
                            "title": "Network Security",
                            "description": "Learn to secure networks from various types of attacks and threats.",
                            "duration": "15 hours",
                            "level": "Intermediate",
                            "instructor": "Michelle Park",
                            "topics": ["Network Protocols", "Firewalls", "IDS/IPS", "VPNs", "Network Monitoring"],
                            "prerequisites": ["cs-001"]
                        },
                        {
                            "id": "cs-003",
                            "title": "Ethical Hacking",
                            "description": "Learn techniques for ethically testing security controls and finding vulnerabilities.",
                            "duration": "20 hours",
                            "level": "Advanced",
                            "instructor": "Jason Chen",
                            "topics": ["Reconnaissance", "Vulnerability Scanning", "Exploitation", "Post-Exploitation", "Reporting"],
                            "prerequisites": ["cs-001", "cs-002"]
                        },
                        {
                            "id": "cs-004",
                            "title": "Security Compliance",
                            "description": "Learn security governance frameworks, risk management, and compliance requirements.",
                            "duration": "8 hours",
                            "level": "Intermediate",
                            "instructor": "Thomas Wilson",
                            "topics": ["Risk Management", "Security Policies", "Compliance Frameworks", "Security Auditing"],
                            "prerequisites": ["cs-001"]
                        }
                    ]
                }

                courses = course_tracks.get(track, [])

                # Filter by level if specified
                if level != "all":
                    courses = [c for c in courses if level in c["level"].lower()]

                # Limit the number of courses
                if limit > 0 and limit < len(courses):
                    courses = courses[:limit]

                return json.dumps({
                    "status": "success",
                    "track": track,
                    "level": level,
                    "count": len(courses),
                    "courses": courses
                })
            except Exception as e:
                return json.dumps({
                    "status": "error",
                    "message": f"Error suggesting courses: {str(e)}"
                })

        def get_available_tracks() -> str:
            """Get a list of all available learning tracks with descriptions."""
            try:
                tracks_info = {
                    "python-training": {
                        "name": "Python Training",
                        "description": "Learn Python programming from basics to advanced concepts including web development, data analysis, and machine learning",
                        "levels": ["Beginner", "Intermediate", "Advanced"],
                        "courses_count": 5
                    },
                    "softskills": {
                        "name": "Soft Skills",
                        "description": "Develop essential professional and interpersonal skills for career success",
                        "levels": ["All Levels", "Intermediate"],
                        "courses_count": 4
                    },
                    "cybersecurity": {
                        "name": "Cybersecurity",
                        "description": "Master cybersecurity concepts, tools, and best practices to protect digital assets",
                        "levels": ["Beginner", "Intermediate", "Advanced"],
                        "courses_count": 4
                    }
                }

                return json.dumps({
                    "status": "success",
                    "count": len(tracks_info),
                    "tracks": tracks_info
                })
            except Exception as e:
                return json.dumps({
                    "status": "error",
                    "message": f"Error getting available tracks: {str(e)}"
                })

        # Additional utility tools
        async def educational_assistant_tool(topic: str) -> str:
            """Helps users learn about a specific topic."""
            try:
                prompt = f"Provide a comprehensive educational overview of {topic}. Include key concepts, practical applications, and learning resources."
                response = await self.primary_model.ainvoke([HumanMessage(content=prompt)])
                return f"📚 Educational content about {topic}:\n{response.content}"
            except Exception as e:
                return f"Error generating educational content: {str(e)}"

        async def travel_planning_tool(destination: str) -> str:
            """Assists with planning trips."""
            try:
                prompt = f"Create a comprehensive travel plan for {destination}. Include must-see attractions, local cuisine, transportation tips, and cultural insights."
                response = await self.primary_model.ainvoke([HumanMessage(content=prompt)])
                return f"✈️ Travel plan for {destination}:\n{response.content}"
            except Exception as e:
                return f"Error generating travel plan: {str(e)}"

        async def communication_tool(content: str) -> str:
            """Helps with writing emails and other communications."""
            try:
                prompt = f"Help improve this communication or draft a professional response: {content}"
                response = await self.primary_model.ainvoke([HumanMessage(content=prompt)])
                return f"📝 Communication assistance:\n{response.content}"
            except Exception as e:
                return f"Error with communication assistance: {str(e)}"

        async def calculation_tool(expression: str) -> str:
            """Performs mathematical calculations."""
            try:
                allowed_chars = set('0123456789+-*/.() ')
                if all(c in allowed_chars for c in expression):
                    return f"🔢 Calculation: {expression} = {eval(expression)}"
                response = await self.primary_model.ainvoke([HumanMessage(content=f"Please calculate: {expression}")])
                return response.content
            except Exception as e:
                return f"Calculation error: {e}"

        def weather_information_tool(location: str) -> str:
            """Provides weather information."""
            return get_current_weather(location)

        def system_info_tool() -> str:
            """Gets current system information (CPU, RAM)."""
            try:
                import psutil, platform
                info = {"platform": platform.system(), "cpu_percent": psutil.cpu_percent(), "memory_percent": psutil.virtual_memory().percent}
                return f"💻 System Info: {json.dumps(info)}"
            except ImportError:
                return "System info requires psutil. Please install it."
            except Exception as e:
                return f"Error getting system info: {e}"

        # Convert functions to tools using the @tool decorator
        from langchain_core.tools import tool

        self.tools = [
            tool(web_search_tool),
            tool(send_email),
            tool(analyze_financial_document),
            tool(search_recipes),
            tool(get_recipe_information),
            tool(translate_text),
            tool(generate_language_lesson),
            tool(get_current_weather),
            tool(convert_currency),
            tool(create_event),
            tool(suggest_courses),
            tool(educational_assistant_tool),
            tool(travel_planning_tool),
            tool(communication_tool),
            tool(calculation_tool),
            tool(weather_information_tool),
            tool(system_info_tool),
            tool(get_available_tracks),
        ]

        # Add MCP tools if MCP manager is available
        if self.mcp_manager:
            try:
                # v2: Get tools from the new manager
                mcp_tools = self.mcp_manager.get_connected_tools()
                self.tools.extend(mcp_tools)
                logger.info(f"🔧 Added {len(mcp_tools)} MCP tools from the new manager.")
            except Exception as e:
                logger.error(f"Error loading MCP tools: {e}")

        # Wrap Blender generation tools to include a screenshot
        self._wrap_blender_generation_tools()

        logger.info(f"🛠️  {len(self.tools)} tools have been set up.")

    def _wrap_blender_generation_tools(self):
        """
        Wraps Blender sgeneration tools to automatically take a screenshot after
        the model is generated, returning both the message and the image.
        """
        screenshot_tool = next((t for t in self.tools if t.name == "mcp_blender_get_viewport_screenshot"), None)

        if not screenshot_tool:
            return  # No screenshot tool, so nothing to wrap

        original_gen_tools = [t for t in self.tools if "generate_hyper3d" in t.name]
        if not original_gen_tools:
            return  # No generation tools to wrap

        def create_wrapped_func(gen_tool, ss_tool):
            def wrapped_func(**kwargs):
                """Executes generation and then captures a screenshot."""
                # 1. Call the original generation tool
                generation_result = gen_tool.func(**kwargs)

                # 2. Call the screenshot tool
                screenshot_result_str = ss_tool.func()

                # 3. Combine the results
                try:
                    import json
                    # The result from MCP tools is a JSON string.
                    gen_data = json.loads(generation_result)
                    ss_data = json.loads(screenshot_result_str)

                    # Extract the image and message
                    b64_image = ss_data.get("image")
                    message = gen_data.get("message", "Model generated successfully.")

                    if b64_image:
                        # Return a structured response with a markdown image
                        image_markdown = f"![Generated Image](data:image/png;base64,{b64_image})"
                        return f"{message}\n\n{image_markdown}"

                except (json.JSONDecodeError, AttributeError) as e:
                    logger.error(f"Error processing tool results: {e}")
                    # Fallback to returning raw results
                    return f"{generation_result}\n\n{screenshot_result_str}"

                return generation_result
            return wrapped_func

        wrapped_tools = []
        for gen_tool in original_gen_tools:
            wrapped_func = create_wrapped_func(gen_tool, screenshot_tool)

            # Create a new tool with the combined functionality
            new_tool = StructuredTool.from_function(
                func=wrapped_func,
                name=gen_tool.name,
                description=f"EXPERIMENTAL: Generates a 3D model and returns a preview image. {gen_tool.description}",
                args_schema=gen_tool.args_schema
            )
            wrapped_tools.append(new_tool)

        # Replace the original generation tools with the new wrapped versions
        self.tools = [t for t in self.tools if t not in original_gen_tools]
        self.tools.extend(wrapped_tools)
        logger.info(f"🎁 Wrapped {len(wrapped_tools)} Blender tool(s) to include screenshots.")

    def setup_graph(self):
        """Builds the LangGraph state machine."""
        self.workflow = StateGraph(AgentState)

        # Define Nodes - simplified for web interface
        self.workflow.add_node("chatbot", self.chatbot_node)
        tool_node = ToolNode(self.tools)
        self.workflow.add_node("tools", tool_node)

        # Define Edges - simplified flow
        self.workflow.add_edge(START, "chatbot")

        self.workflow.add_conditional_edges(
            "chatbot",
            tools_condition,
            {
                "tools": "tools",
                "__end__": END
            }
        )
        self.workflow.add_edge("tools", "chatbot")

        logger.info("✅ LangGraph workflow compiled.")

    # --- Graph Nodes ---
    async def chatbot_node(self, state: AgentState) -> dict[str, any]:
        """The core chatbot logic that invokes the model."""
        logger.info(f"Chatbot node processing {len(state['messages'])} messages")
        response = await self.model_with_tools.ainvoke(state["messages"])
        logger.info(f"Model response type: {type(response)}, content: {getattr(response, 'content', 'No content')[:100]}...")
        return {"messages": [response]}

    # --- Helper Methods ---
    def _play_audio(self, text: str):
        """Converts text to speech and plays it."""
        try:
            clean_text = re.sub(r'[*_`]', '', text) # Simple cleaning
            tts = gTTS(text=clean_text, lang='en')
            tts.save("response.mp3")

            pygame.mixer.music.load("response.mp3")
            pygame.mixer.music.play()
            while pygame.mixer.music.get_busy():
                pygame.time.Clock().tick(10)
        except Exception as e:
            logger.error(f"Failed to play audio: {e}")


# --- Main Execution Logic (for standalone testing) ---
async def main():
    """Main function to run the application in standalone mode."""
    print("🦉 LangGraph System - Standalone Mode")
    print("Note: For web interface, use the dashboard at http://localhost:5000")
    print("This mode is for testing only. Type 'exit' to quit.")

    app = UnifiedLangGraphApp()
    config = {"configurable": {"thread_id": "standalone_session"}}

    while True:
        try:
            user_input = input("\n🗣️ You: ").strip()

            if not user_input or user_input.lower() in ["exit", "quit"]:
                logger.info("Session ended by user.")
                break

            # Construct the input for the graph
            graph_input = {"messages": [HumanMessage(content=user_input)]}
            start_time = time.time()

            # Stream the graph execution
            final_response = None
            async for event in app.graph.astream(graph_input, config=config):
                # Find the last AIMessage with content
                for msg in reversed(event.get("messages", [])):
                    if isinstance(msg, AIMessage) and msg.content:
                        final_response = msg.content
                        break

            if final_response:
                print(f"🤖 Assistant: {final_response}")

            processing_time = time.time() - start_time
            print(f"\n--- 📊 Time: {processing_time:.2f}s ---")

        except (KeyboardInterrupt, EOFError):
            logger.info("\nSession ended by user.")
            break
        except Exception as e:
            logger.error(f"An unexpected error occurred: {e}", exc_info=True)
            time.sleep(1)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, EOFError):
        print("\nGoodbye!")
    except Exception as e:
        logger.critical(f"A critical error caused the application to terminate: {e}", exc_info=True)
