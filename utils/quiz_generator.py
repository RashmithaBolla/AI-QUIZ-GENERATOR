"""
Quiz Generator Module
Handles quiz generation logic, validation, and data persistence.
"""

import json
import os
import re


# Path for storing generated quizzes
QUIZ_DATA_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "generated_quizzes.json")


def save_quiz(quiz_id, ppt_info, difficulty, question_count, questions):
    """
    Save a generated quiz to persistent storage.

    Args:
        quiz_id (str): Unique identifier for the quiz
        ppt_info (dict): Information about the source PPT file
        difficulty (str): Difficulty level selected
        question_count (int): Number of questions generated
        questions (list): List of question objects
    """
    quiz_data = {
        "quiz_id": quiz_id,
        "ppt_info": ppt_info,
        "difficulty": difficulty,
        "question_count": question_count,
        "questions": questions,
        "status": "generated"
    }

    # Ensure data directory exists
    data_dir = os.path.dirname(QUIZ_DATA_FILE)
    os.makedirs(data_dir, exist_ok=True)

    # Load existing quizzes
    existing_quizzes = {}
    if os.path.exists(QUIZ_DATA_FILE):
        try:
            with open(QUIZ_DATA_FILE, "r", encoding="utf-8") as f:
                existing_quizzes = json.load(f)
        except (json.JSONDecodeError, IOError):
            existing_quizzes = {}

    # Add new quiz
    existing_quizzes[quiz_id] = quiz_data

    # Save back to file
    with open(QUIZ_DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(existing_quizzes, f, indent=2, ensure_ascii=False)


def load_quiz(quiz_id):
    """
    Load a quiz from persistent storage.

    Args:
        quiz_id (str): The unique quiz identifier

    Returns:
        dict: Quiz data or None if not found
    """
    if not os.path.exists(QUIZ_DATA_FILE):
        return None

    try:
        with open(QUIZ_DATA_FILE, "r", encoding="utf-8") as f:
            quizzes = json.load(f)
        return quizzes.get(quiz_id)
    except (json.JSONDecodeError, IOError):
        return None


def validate_quiz_data(questions, expected_count):
    """
    Validate the structure and content of generated quiz questions.

    Args:
        questions (list): List of question objects from AI
        expected_count (int): Expected number of questions

    Returns:
        tuple: (is_valid, error_message)
    """
    if not questions or not isinstance(questions, list):
        return False, "No questions generated. The AI returned an empty response."

    if len(questions) != expected_count:
        return False, f"Expected {expected_count} questions but got {len(questions)}."

    for idx, question in enumerate(questions):
        if not isinstance(question, dict):
            return False, f"Question {idx + 1} is not a valid object."

        # Check required fields
        required_fields = ["question", "options", "correctAnswer", "explanation"]
        for field in required_fields:
            if field not in question:
                return False, f"Question {idx + 1} is missing required field: '{field}'."

        # Validate question text
        if not isinstance(question["question"], str) or not question["question"].strip():
            return False, f"Question {idx + 1} has invalid or empty question text."

        # Validate options
        options = question["options"]
        if not isinstance(options, list) or len(options) != 4:
            return False, f"Question {idx + 1} must have exactly 4 options."

        for opt_idx, option in enumerate(options):
            if not isinstance(option, str) or not option.strip():
                return False, f"Question {idx + 1}, option {opt_idx + 1} is invalid or empty."

        # Validate correct answer
        correct = question["correctAnswer"]
        if correct not in options:
            return False, f"Question {idx + 1}: correctAnswer must be one of the options."

        # Validate explanation
        if not isinstance(question["explanation"], str) or not question["explanation"].strip():
            return False, f"Question {idx + 1} has invalid or empty explanation."

        # Check for duplicate options
        if len(set(options)) != 4:
            return False, f"Question {idx + 1} contains duplicate options."

    return True, "Validation passed."


def clean_ai_response(response_text):
    """
    Clean and extract JSON from AI response text.
    Handles markdown code blocks and other formatting.

    Args:
        response_text (str): Raw response from AI

    Returns:
        str: Cleaned JSON string
    """
    if not response_text:
        return ""

    # Remove markdown code block markers
    cleaned = re.sub(r'```json\s*', '', response_text)
    cleaned = re.sub(r'```\s*', '', cleaned)

    # Remove any leading/trailing whitespace
    cleaned = cleaned.strip()

    # Try to find JSON array in the response
    json_match = re.search(r'\[.*\]', cleaned, re.DOTALL)
    if json_match:
        return json_match.group()

    return cleaned