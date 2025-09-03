from camel.toolkits import FunctionTool
from typing import List, Dict, Any
import json
import os
from dotenv import load_dotenv
import random
import datetime
import google.generativeai as genai

# Load environment variables
load_dotenv()

class LanguageToolkit:
    """A toolkit for language learning and translation."""

    def __init__(self):
        """Initialize the LanguageToolkit with API credentials from environment variables."""
        try:
            # API credentials for Gemini service
            self.gemini_api_key = os.getenv("GOOGLE_API_KEY")

            # Configure Gemini API if key is available
            if self.gemini_api_key:
                genai.configure(api_key=self.gemini_api_key)
                self.gemini_model = genai.GenerativeModel('gemini-2.0-flash')
                print("Gemini API configured successfully for translations")
            else:
                print("Gemini API key not found - translation will use simulation mode")

            # Set up supported languages
            self._initialize_languages()

            # User progress tracking
            self.user_progress = {}

            print("LanguageToolkit initialized successfully")
        except Exception as e:
            print(f"Warning: {e}")
            print("LanguageToolkit will not be fully available")

    def _initialize_languages(self):
        """Initialize the supported languages data."""
        self.supported_languages = {
            "es": {
                "name": "Spanish",
                "difficulty_levels": ["beginner", "intermediate", "advanced"],
                "topics": ["greetings", "food", "travel", "business", "culture", "everyday conversation"]
            },
            "fr": {
                "name": "French",
                "difficulty_levels": ["beginner", "intermediate", "advanced"],
                "topics": ["greetings", "food", "travel", "business", "culture", "everyday conversation"]
            },
            "de": {
                "name": "German",
                "difficulty_levels": ["beginner", "intermediate", "advanced"],
                "topics": ["greetings", "food", "travel", "business", "culture", "everyday conversation"]
            },
            "it": {
                "name": "Italian",
                "difficulty_levels": ["beginner", "intermediate", "advanced"],
                "topics": ["greetings", "food", "travel", "business", "culture", "everyday conversation"]
            },
            "ja": {
                "name": "Japanese",
                "difficulty_levels": ["beginner", "intermediate", "advanced"],
                "topics": ["greetings", "food", "travel", "business", "culture", "everyday conversation"]
            },
            "zh": {
                "name": "Chinese (Mandarin)",
                "difficulty_levels": ["beginner", "intermediate", "advanced"],
                "topics": ["greetings", "food", "travel", "business", "culture", "everyday conversation"]
            }
        }

        # Sample vocabulary and phrases (simplified for demo)
        self.language_content = {
            "es": {
                "beginner": {
                    "greetings": {
                        "vocabulary": ["hola", "adiós", "buenos días", "buenas noches", "gracias", "por favor"],
                        "phrases": ["¿Cómo estás? - How are you?", "Me llamo... - My name is...", "Mucho gusto - Nice to meet you"]
                    },
                    "food": {
                        "vocabulary": ["agua", "pan", "carne", "pescado", "fruta", "verdura"],
                        "phrases": ["Tengo hambre - I'm hungry", "La cuenta, por favor - The bill, please", "Está delicioso - It's delicious"]
                    }
                },
                "intermediate": {
                    "travel": {
                        "vocabulary": ["hotel", "aeropuerto", "tren", "billete", "reserva", "turista"],
                        "phrases": ["¿Dónde está el hotel? - Where is the hotel?", "Necesito un taxi - I need a taxi"]
                    }
                }
                # More content would be added for actual implementation
            },
            # Similar structure for other languages
            "fr": {
                "beginner": {
                    "greetings": {
                        "vocabulary": ["bonjour", "au revoir", "merci", "s'il vous plaît", "comment allez-vous"],
                        "phrases": ["Comment allez-vous? - How are you?", "Je m'appelle... - My name is...", "Enchanté - Nice to meet you"]
                    }
                }
                # More content would be added for actual implementation
            }
            # More languages would be added
        }

    def get_supported_languages(self) -> str:
        """
        Returns a list of supported languages for learning and translation.

        Returns:
            str: JSON string with the list of supported languages and their details
        """
        return json.dumps({
            "supported_languages": self.supported_languages,
            "count": len(self.supported_languages)
        })

    def translate_text(self, text: str, source_language: str = "auto", target_language: str = "en") -> str:
        """
        Translate text from source language to target language using Gemini.

        Args:
            text (str): Text to translate
            source_language (str): Source language code (use "auto" for auto-detection)
            target_language (str): Target language code

        Returns:
            str: JSON string with the translation result
        """
        # Check if target language is supported
        if target_language not in self.supported_languages and target_language != "en":
            return json.dumps({
                "error": f"Target language '{target_language}' is not supported. Use get_supported_languages to see available options."
            })

        try:
            # Map language codes to full language names for clearer prompting
            language_names = {
                "en": "English",
                "es": "Spanish",
                "fr": "French",
                "de": "German",
                "it": "Italian",
                "ja": "Japanese",
                "zh": "Mandarin Chinese",
                "auto": "Auto-detect"
            }

            source_language_name = language_names.get(source_language, source_language)
            target_language_name = language_names.get(target_language, target_language)

            # Use Gemini for translation if API key is available
            if self.gemini_api_key:
                # Create a clear, specific prompt for Gemini
                if source_language == "auto":
                    prompt = f"Translate the following text to {target_language_name}. Return only the translation without any explanation or notes: {text}"
                else:
                    prompt = f"Translate the following text from {source_language_name} to {target_language_name}. Return only the translation without any explanation or notes: {text}"

                # Get translation from Gemini
                response = self.gemini_model.generate_content(prompt)
                translation = response.text.strip()
            else:
                # Simulate a translation for demo/testing
                translation = f"[Simulated translation of '{text}' from {source_language} to {target_language}]"

            return json.dumps({
                "original_text": text,
                "translated_text": translation,
                "source_language": source_language,
                "target_language": target_language
            })

        except Exception as e:
            return json.dumps({
                "error": f"An error occurred during translation: {str(e)}"
            })

    def generate_lesson(self, language_code: str, topic: str = "greetings", difficulty: str = "beginner", user_id: str = "default") -> str:
        """
        Generate a personalized language learning lesson.

        Args:
            language_code (str): The language code (e.g., 'es' for Spanish)
            topic (str): The topic for the lesson (e.g., 'greetings', 'food', 'travel')
            difficulty (str): The difficulty level (beginner, intermediate, advanced)
            user_id (str): Identifier for the user to track progress

        Returns:
            str: JSON string with the lesson content
        """
        # Check if language is supported
        if language_code not in self.supported_languages:
            return json.dumps({
                "error": f"Language '{language_code}' is not supported. Use get_supported_languages to see available options."
            })

        # Check if difficulty level is valid
        if difficulty not in self.supported_languages[language_code]["difficulty_levels"]:
            return json.dumps({
                "error": f"Difficulty level '{difficulty}' is not valid for {self.supported_languages[language_code]['name']}."
            })

        # Check if topic is valid
        if topic not in self.supported_languages[language_code]["topics"]:
            return json.dumps({
                "error": f"Topic '{topic}' is not available for {self.supported_languages[language_code]['name']}."
            })

        try:
            # Get previous user progress to adapt content difficulty
            user_key = f"{user_id}_{language_code}"
            if user_key in self.user_progress:
                # Adapt difficulty based on user progress
                progress = self.user_progress[user_key]

                # If user is doing well, potentially increase the challenge
                if progress.get("success_rate", 0) > 0.8 and difficulty == "beginner":
                    # Suggest more challenging content
                    recommended_difficulty = "intermediate"
                else:
                    recommended_difficulty = difficulty
            else:
                # New user, start with requested difficulty
                recommended_difficulty = difficulty

            # For simplicity in this example, we'll use the predefined content
            # In a real implementation, this would be more dynamic and personalized
            language_name = self.supported_languages[language_code]["name"]

            # Generate content based on available data
            # If the exact content isn't available, generate a placeholder
            if language_code in self.language_content and \
               recommended_difficulty in self.language_content[language_code] and \
               topic in self.language_content[language_code][recommended_difficulty]:

                content = self.language_content[language_code][recommended_difficulty][topic]
                vocabulary = content.get("vocabulary", ["Sample vocabulary 1", "Sample vocabulary 2"])
                phrases = content.get("phrases", ["Sample phrase 1", "Sample phrase 2"])
            else:
                # Generate placeholder content
                vocabulary = [f"Sample {language_name} vocabulary 1", f"Sample {language_name} vocabulary 2"]
                phrases = [f"Sample {language_name} phrase 1", f"Sample {language_name} phrase 2"]

            # Generate exercises based on content
            exercises = [
                {
                    "type": "vocabulary_matching",
                    "instructions": "Match these words with their meanings",
                    "items": [{"word": word, "hint": f"Hint for {word}"} for word in vocabulary[:4]]
                },
                {
                    "type": "phrase_completion",
                    "instructions": "Complete these phrases",
                    "items": [{"phrase": phrase.split(" - ")[0] + "...", "answer": phrase.split(" - ")[1] if " - " in phrase else "Answer"} for phrase in phrases[:3]]
                }
            ]

            # Create the lesson
            lesson = {
                "language": language_name,
                "language_code": language_code,
                "title": f"{language_name} {topic.capitalize()} for {difficulty.capitalize()} Learners",
                "difficulty": recommended_difficulty,
                "topic": topic,
                "vocabulary": vocabulary,
                "phrases": phrases,
                "exercises": exercises,
                "created_at": datetime.datetime.now().isoformat(),
                "lesson_id": f"{language_code}_{topic}_{difficulty}_{random.randint(1000, 9999)}"
            }

            return json.dumps({
                "status": "success",
                "lesson": lesson,
                "recommended_difficulty": recommended_difficulty
            })

        except Exception as e:
            return json.dumps({
                "error": f"An error occurred while generating the lesson: {str(e)}"
            })

    def track_progress(self, user_id: str, language_code: str, lesson_id: str, activity: str, correct: int, total: int) -> str:
        """
        Track user progress in language learning to adapt future content.

        Args:
            user_id (str): Identifier for the user
            language_code (str): Language code
            lesson_id (str): Identifier for the lesson
            activity (str): Type of activity (e.g., vocabulary, phrases, listening)
            correct (int): Number of correct answers
            total (int): Total number of questions

        Returns:
            str: JSON string with updated progress stats
        """
        if language_code not in self.supported_languages:
            return json.dumps({
                "error": f"Language '{language_code}' is not supported."
            })

        try:
            # Create user progress key
            user_key = f"{user_id}_{language_code}"

            # Initialize user progress if not exists
            if user_key not in self.user_progress:
                self.user_progress[user_key] = {
                    "user_id": user_id,
                    "language_code": language_code,
                    "lessons_completed": 0,
                    "activities": {},
                    "last_activity": None,
                    "total_correct": 0,
                    "total_questions": 0,
                    "success_rate": 0.0,
                    "current_streak": 0,
                    "current_level": "beginner"
                }

            # Update progress
            progress = self.user_progress[user_key]

            # Update activity stats
            if activity not in progress["activities"]:
                progress["activities"][activity] = {
                    "completed": 0,
                    "correct": 0,
                    "total": 0,
                    "success_rate": 0.0
                }

            progress["activities"][activity]["completed"] += 1
            progress["activities"][activity]["correct"] += correct
            progress["activities"][activity]["total"] += total
            progress["activities"][activity]["success_rate"] = progress["activities"][activity]["correct"] / progress["activities"][activity]["total"]

            # Update overall stats
            progress["total_correct"] += correct
            progress["total_questions"] += total
            progress["success_rate"] = progress["total_correct"] / progress["total_questions"] if progress["total_questions"] > 0 else 0
            progress["last_activity"] = datetime.datetime.now().isoformat()

            # Check if this is a new lesson completion
            if "last_lesson_id" not in progress or progress["last_lesson_id"] != lesson_id:
                progress["lessons_completed"] += 1
                progress["last_lesson_id"] = lesson_id

            # Update streak (simplified version)
            if "last_activity_date" not in progress:
                progress["current_streak"] = 1
            else:
                last_date = datetime.datetime.fromisoformat(progress["last_activity_date"].split("T")[0])
                today = datetime.datetime.now().date()
                yesterday = (datetime.datetime.now() - datetime.timedelta(days=1)).date()

                if last_date.date() == yesterday:
                    progress["current_streak"] += 1
                elif last_date.date() != today:
                    progress["current_streak"] = 1

            progress["last_activity_date"] = datetime.datetime.now().isoformat()

            # Determine if user should level up
            if progress["success_rate"] > 0.8 and progress["lessons_completed"] >= 5:
                current_level_index = self.supported_languages[language_code]["difficulty_levels"].index(progress["current_level"])
                if current_level_index < len(self.supported_languages[language_code]["difficulty_levels"]) - 1:
                    next_level = self.supported_languages[language_code]["difficulty_levels"][current_level_index + 1]
                    if progress["current_level"] != next_level:
                        progress["current_level"] = next_level
                        level_up = True
                    else:
                        level_up = False
                else:
                    level_up = False
            else:
                level_up = False

            # Save updated progress
            self.user_progress[user_key] = progress

            return json.dumps({
                "status": "success",
                "user_id": user_id,
                "language": self.supported_languages[language_code]["name"],
                "lessons_completed": progress["lessons_completed"],
                "current_streak": progress["current_streak"],
                "success_rate": progress["success_rate"],
                "current_level": progress["current_level"],
                "level_up": level_up,
                "recommendations": self._generate_recommendations(user_key)
            })

        except Exception as e:
            return json.dumps({
                "error": f"An error occurred while tracking progress: {str(e)}"
            })

    def _generate_recommendations(self, user_key: str) -> Dict[str, Any]:
        """Generate personalized recommendations based on user progress."""
        if user_key not in self.user_progress:
            return {"message": "No progress data available for recommendations"}

        progress = self.user_progress[user_key]
        language_code = progress["language_code"]

        # Find weak areas
        weak_activities = []
        for activity, stats in progress["activities"].items():
            if stats["success_rate"] < 0.6:
                weak_activities.append(activity)

        # Generate recommendations
        recommendations = {
            "suggested_topics": [],
            "practice_areas": weak_activities,
            "next_level_progress": f"{int(progress['success_rate'] * 100)}% towards {progress['current_level']}"
        }

        # Suggest topics based on progress
        if progress["current_level"] in ["beginner", "intermediate"]:
            # Suggest topics from current level that haven't been covered
            available_topics = self.supported_languages[language_code]["topics"]
            completed_topics = [key.split("_")[1] for key in progress.get("completed_lessons", [])]
            suggested_topics = [topic for topic in available_topics if topic not in completed_topics]

            if suggested_topics:
                recommendations["suggested_topics"] = suggested_topics[:3]

        return recommendations

    def get_vocabulary_list(self, language_code: str, topic: str = None, difficulty: str = "beginner", limit: int = 20) -> str:
        """
        Get a vocabulary list for a specific language and topic.

        Args:
            language_code (str): The language code (e.g., 'es' for Spanish)
            topic (str, optional): The topic for the vocabulary list
            difficulty (str): The difficulty level (beginner, intermediate, advanced)
            limit (int): Maximum number of vocabulary items to return

        Returns:
            str: JSON string with the vocabulary list
        """
        if language_code not in self.supported_languages:
            return json.dumps({
                "error": f"Language '{language_code}' is not supported. Use get_supported_languages to see available options."
            })

        try:
            language_name = self.supported_languages[language_code]["name"]

            # Collect vocabulary based on language, difficulty, and optional topic
            vocabulary_items = []

            # In a real implementation, this would pull from a comprehensive database
            # For now, we'll use the predefined content or generate placeholders
            if language_code in self.language_content and difficulty in self.language_content[language_code]:
                if topic:
                    # Get vocabulary for specific topic
                    if topic in self.language_content[language_code][difficulty]:
                        vocabulary_items = self.language_content[language_code][difficulty][topic].get("vocabulary", [])
                else:
                    # Get vocabulary from all topics at this difficulty
                    for topic_data in self.language_content[language_code][difficulty].values():
                        vocabulary_items.extend(topic_data.get("vocabulary", []))

            # If we don't have enough items, generate placeholders
            if len(vocabulary_items) < limit:
                vocabulary_items.extend([f"Sample {language_name} word {i+1}" for i in range(limit - len(vocabulary_items))])

            # Limit the number of items
            vocabulary_items = vocabulary_items[:limit]

            # Format the vocabulary items
            formatted_vocabulary = []
            for i, word in enumerate(vocabulary_items):
                formatted_vocabulary.append({
                    "id": i + 1,
                    "word": word,
                    "translation": f"[Translation of '{word}' in English]",  # In a real implementation, this would be the actual translation
                    "example": f"[Example sentence using '{word}']",  # In a real implementation, this would be a real example
                    "difficulty": difficulty
                })

            return json.dumps({
                "status": "success",
                "language": language_name,
                "language_code": language_code,
                "topic": topic if topic else "all topics",
                "difficulty": difficulty,
                "count": len(formatted_vocabulary),
                "vocabulary": formatted_vocabulary
            })

        except Exception as e:
            return json.dumps({
                "error": f"An error occurred while retrieving vocabulary: {str(e)}"
            })

    def get_tools(self) -> List[FunctionTool]:
        """
        Returns a list of all language tools.

        Returns:
            List[FunctionTool]: A list of language-related function tools.
        """
        return [
            FunctionTool(self.get_supported_languages),
            FunctionTool(self.translate_text),
            FunctionTool(self.generate_lesson),
            FunctionTool(self.track_progress),
            FunctionTool(self.get_vocabulary_list)
        ]

# Create individual function tools for direct use
try:
    language_toolkit = LanguageToolkit()
    # Language tools
    get_supported_languages_tool = FunctionTool(language_toolkit.get_supported_languages)
    translate_text_tool = FunctionTool(language_toolkit.translate_text)
    generate_lesson_tool = FunctionTool(language_toolkit.generate_lesson)
    track_progress_tool = FunctionTool(language_toolkit.track_progress)
    get_vocabulary_list_tool = FunctionTool(language_toolkit.get_vocabulary_list)
except Exception as e:
    print(f"Warning: {e}")
    print("Language tools will not be available.")
    get_supported_languages_tool = None
    translate_text_tool = None
    generate_lesson_tool = None
    track_progress_tool = None
    get_vocabulary_list_tool = None

def test_language_toolkit():
    """Test the LanguageToolkit functionality."""
    toolkit = LanguageToolkit()

    # Test getting supported languages
    print("Testing getting supported languages...")
    result = toolkit.get_supported_languages()
    print(f"Result: {result}\n")

    # Test text translation with Gemini
    print("Testing Gemini-powered text translation...")
    result = toolkit.translate_text(
        text="Hello, how are you today?",
        source_language="en",
        target_language="es"
    )
    print(f"Result: {result}\n")

    # Test another translation example
    print("Testing another translation example...")
    result = toolkit.translate_text(
        text="I would like to learn this language",
        source_language="en",
        target_language="fr"
    )
    print(f"Result: {result}\n")

    # Test auto-detection
    print("Testing language auto-detection...")
    result = toolkit.translate_text(
        text="Hola, ¿cómo estás?",
        source_language="auto",
        target_language="en"
    )
    print(f"Result: {result}\n")

    # Test generating a lesson
    print("Testing lesson generation...")
    result = toolkit.generate_lesson(
        language_code="es",
        topic="greetings",
        difficulty="beginner",
        user_id="test_user"
    )
    print(f"Result: {result}\n")

    # Test tracking progress
    print("Testing progress tracking...")
    result = toolkit.track_progress(
        user_id="test_user",
        language_code="es",
        lesson_id="es_greetings_beginner_1234",
        activity="vocabulary",
        correct=8,
        total=10
    )
    print(f"Result: {result}\n")

    # Test getting vocabulary list
    print("Testing vocabulary list retrieval...")
    result = toolkit.get_vocabulary_list(
        language_code="es",
        topic="food",
        difficulty="beginner",
        limit=10
    )
    print(f"Result: {result}\n")

def main():
    """Main function to test the LanguageToolkit."""
    test_language_toolkit()

if __name__ == "__main__":
    main()
