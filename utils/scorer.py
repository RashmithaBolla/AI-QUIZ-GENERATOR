"""
Scorer Module
Handles quiz scoring, evaluating user answers against correct answers,
and generating detailed feedback with AI-powered explanations.
"""


def calculate_score(user_answers, questions):
    """
    Calculate the user's score by comparing their answers with correct answers.

    Args:
        user_answers (dict): Dictionary of {question_index: selected_option}
        questions (list): List of question objects from the quiz

    Returns:
        dict: {
            "score": int (number of correct answers),
            "total": int (total number of questions),
            "percentage": float (percentage score),
            "correct_details": list of dicts for correct answers,
            "wrong_details": list of dicts for wrong answers with explanations
        }
    """
    correct_details = []
    wrong_details = []

    for idx, question in enumerate(questions):
        question_key = str(idx)
        user_answer = user_answers.get(question_key)

        if user_answer is None:
            # Question was not answered - treat as wrong
            wrong_details.append({
                "question_number": idx + 1,
                "question": question["question"],
                "options": question["options"],
                "user_answer": "Not answered",
                "correct_answer": question["correctAnswer"],
                "explanation": question.get("explanation", "No explanation available.")
            })
            continue

        is_correct = (user_answer == question["correctAnswer"])

        if is_correct:
            correct_details.append({
                "question_number": idx + 1,
                "question": question["question"],
                "options": question["options"],
                "correct_answer": question["correctAnswer"]
            })
        else:
            wrong_details.append({
                "question_number": idx + 1,
                "question": question["question"],
                "options": question["options"],
                "user_answer": user_answer,
                "correct_answer": question["correctAnswer"],
                "explanation": question.get("explanation", "No explanation available.")
            })

    score = len(correct_details)
    total = len(questions)
    percentage = round((score / total) * 100, 2) if total > 0 else 0

    return {
        "score": score,
        "total": total,
        "percentage": percentage,
        "correct_details": correct_details,
        "wrong_details": wrong_details
    }


def get_performance_message(percentage):
    """
    Return a performance message based on the percentage score.

    Args:
        percentage (float): The user's percentage score

    Returns:
        str: Performance message
    """
    if percentage >= 90:
        return "Excellent! Outstanding performance! You have mastered this material."
    elif percentage >= 75:
        return "Good job! You have a solid understanding of the content."
    elif percentage >= 50:
        return "Fair effort. Consider reviewing the topics you missed for better understanding."
    else:
        return "Needs Improvement. We recommend studying the material again and retaking the quiz."


def generate_feedback_for_wrong_answers(wrong_details):
    """
    Generate structured feedback for each wrong answer.

    Args:
        wrong_details (list): List of wrong answer details

    Returns:
        list: Feedback objects with detailed explanations
    """
    feedback_list = []

    for detail in wrong_details:
        feedback = {
            "question_number": detail["question_number"],
            "question": detail["question"],
            "options": detail["options"],
            "user_answer": detail["user_answer"],
            "correct_answer": detail["correct_answer"],
            "explanation": detail["explanation"],
            "feedback_text": (
                f"Your answer: '{detail['user_answer']}' is incorrect. "
                f"The correct answer is: '{detail['correct_answer']}'. "
                f"{detail['explanation']}"
            )
        }
        feedback_list.append(feedback)

    return feedback_list