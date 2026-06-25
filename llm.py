"""
LLM Module - OpenRouter API Integration
Handles communication with OpenRouter API to generate quiz questions
using the specified AI model.
"""

import os
import json
import requests
from dotenv import load_dotenv
from utils.quiz_generator import clean_ai_response, validate_quiz_data

# Load environment variables from .env file (explicit path)
dotenv_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.env')
load_dotenv(dotenv_path)

# OpenRouter API Configuration
API_KEY = os.getenv("OPENROUTER_API_KEY")
BASE_URL = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")
MODEL_NAME = os.getenv("MODEL_NAME", "deepseek/deepseek-chat-v3")

# API endpoint for chat completions
CHAT_ENDPOINT = f"{BASE_URL}/chat/completions"


def generate_mcqs(text, difficulty, question_count):
    """
    Generate multiple-choice questions using OpenRouter LLM.

    Args:
        text (str): Extracted text from PowerPoint presentation
        difficulty (str): Difficulty level - "Simple", "Medium", or "Complex"
        question_count (int): Number of questions to generate (5-30)

    Returns:
        dict: {
            "success": bool,
            "questions": list (if successful),
            "error": str (if failed)
        }
    """
    # Validate inputs
    if not text or not text.strip():
        return {"success": False, "error": "No text content provided to generate quiz."}

    if not isinstance(question_count, int) or question_count < 5 or question_count > 30:
        return {"success": False, "error": "Question count must be between 5 and 30."}

    valid_difficulties = ["Simple", "Medium", "Complex"]
    if difficulty not in valid_difficulties:
        return {"success": False, "error": f"Invalid difficulty. Choose from: {', '.join(valid_difficulties)}"}

    # Check API key
    if not API_KEY or API_KEY == "YOUR_API_KEY":
        return {
            "success": False,
            "error": "OpenRouter API key is not configured. Please set your API key in the .env file."
        }

    # Prepare the prompt for the AI model
    prompt = build_prompt(text, difficulty, question_count)

    # Prepare API request payload
    payload = {
        "model": MODEL_NAME,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are an expert quiz generator that creates high-quality multiple-choice questions. "
                    "You must ALWAYS return your response as a valid JSON array. "
                    "Each question object must have these exact fields: "
                    '"question", "options" (exactly 4 strings), "correctAnswer" (one of the options), '
                    '"explanation" (detailed explanation). '
                    "Return ONLY the JSON array, no additional text or markdown formatting."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        "temperature": 0.7,
        "max_tokens": 4000,
        "top_p": 0.9
    }

    # Headers for the API request
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "http://localhost:5000",
        "X-Title": "AI Quiz Generator"
    }

    try:
        # Make API request to OpenRouter
        response = requests.post(
            CHAT_ENDPOINT,
            headers=headers,
            json=payload,
            timeout=60
        )

        # Check for HTTP errors
        if response.status_code == 401:
            return {"success": False, "error": "Invalid API key. Please check your OpenRouter API key."}
        elif response.status_code == 429:
            return {"success": False, "error": "Rate limit exceeded. Please try again later."}
        elif response.status_code != 200:
            return {
                "success": False,
                "error": f"OpenRouter API error (HTTP {response.status_code}): {response.text}"
            }

        # Parse response
        response_data = response.json()

        # Extract the AI response text
        if "choices" not in response_data or len(response_data["choices"]) == 0:
            return {"success": False, "error": "AI returned an empty response. Please try again."}

        ai_response = response_data["choices"][0]["message"]["content"]

        if not ai_response or not ai_response.strip():
            return {"success": False, "error": "AI returned an empty response. Please try again."}

        # Clean and parse the AI response
        cleaned_response = clean_ai_response(ai_response)

        try:
            questions = json.loads(cleaned_response)
        except json.JSONDecodeError:
            return {
                "success": False,
                "error": (
                    "AI returned an invalid response format. "
                    "Please try again with a different difficulty or question count."
                )
            }

        # Validate the generated questions
        is_valid, validation_message = validate_quiz_data(questions, question_count)
        if not is_valid:
            return {"success": False, "error": f"AI generated invalid quiz data: {validation_message}"}

        return {"success": True, "questions": questions}

    except requests.exceptions.Timeout:
        return {"success": False, "error": "Request timed out. The AI model took too long to respond. Please try again."}
    except requests.exceptions.ConnectionError:
        return {
            "success": False,
            "error": "Could not connect to OpenRouter API. Please check your internet connection."
        }
    except Exception as e:
        return {"success": False, "error": f"An unexpected error occurred: {str(e)}"}


def build_prompt(text, difficulty, question_count):
    """
    Build the prompt for the AI model based on extracted text and user preferences.

    Args:
        text (str): Extracted text from PowerPoint
        difficulty (str): Difficulty level
        question_count (int): Number of questions

    Returns:
        str: Formatted prompt
    """
    # Difficulty-specific instructions
    difficulty_instructions = {
        "Simple": (
            "Create SIMPLE questions focused on:\n"
            "- Definitions of key terms\n"
            "- Direct facts stated in the text\n"
            "- Basic recall questions\n"
            "- Simple true/false style concepts"
        ),
        "Medium": (
            "Create MEDIUM difficulty questions focused on:\n"
            "- Understanding and interpreting concepts\n"
            "- Relationships between different ideas\n"
            "- Applying concepts to examples\n"
            "- Cause and effect relationships"
        ),
        "Complex": (
            "Create COMPLEX questions focused on:\n"
            "- Analysis and evaluation of concepts\n"
            "- Scenario-based problem solving\n"
            "- Critical thinking and synthesis\n"
            "- Connecting multiple ideas across different sections"
        )
    }

    diff_instruction = difficulty_instructions.get(difficulty, difficulty_instructions["Medium"])

    prompt = f"""Based on the following text from a PowerPoint presentation, generate exactly {question_count} multiple-choice questions at {difficulty.upper()} difficulty level.

{diff_instruction}

IMPORTANT REQUIREMENTS:
1. Generate exactly {question_count} questions - no more, no less
2. Each question must have exactly 4 options (A, B, C, D)
3. Each question must have exactly one correct answer
4. Create realistic and plausible wrong answers (distractors)
5. No duplicate questions or options within a question
6. Questions should be based on the actual content provided

OUTPUT FORMAT (return as a JSON array):
[
  {{
    "question": "Question text here?",
    "options": ["Option A", "Option B", "Option C", "Option D"],
    "correctAnswer": "Option A",
    "explanation": "Detailed explanation of why this answer is correct and key concept to remember."
  }}
]

TEXT CONTENT:
{text}

Now generate exactly {question_count} {difficulty.lower()} difficulty multiple-choice questions based on the text above. Return ONLY the JSON array."""

    return prompt


def test_api_connection():
    """
    Test the connection to OpenRouter API.

    Returns:
        dict: {"success": bool, "message": str}
    """
    if not API_KEY or API_KEY == "YOUR_API_KEY":
        return {"success": False, "message": "API key not configured. Set OPENROUTER_API_KEY in .env"}

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    try:
        response = requests.get(
            f"{BASE_URL}/models",
            headers=headers,
            timeout=10
        )

        if response.status_code == 200:
            return {"success": True, "message": "API connection successful."}
        elif response.status_code == 401:
            return {"success": False, "message": "Invalid API key."}
        else:
            return {"success": False, "message": f"API error: {response.status_code}"}

    except requests.exceptions.ConnectionError:
        return {"success": False, "message": "Could not connect to OpenRouter."}
    except Exception as e:
        return {"success": False, "message": f"Connection test failed: {str(e)}"}