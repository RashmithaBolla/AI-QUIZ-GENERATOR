"""
AI Quiz Generator - Flask Application
Main application with routes for upload, quiz generation, display, submission, and results.
"""

import os
import uuid
from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from werkzeug.utils import secure_filename
from dotenv import load_dotenv

from utils.ppt_parser import extract_text_from_ppt, get_text_preview
from utils.quiz_generator import save_quiz, load_quiz
from utils.scorer import calculate_score, get_performance_message
from llm import generate_mcqs

# Load environment variables
load_dotenv()

# Initialize Flask application
app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "ai-quiz-generator-secret-key-2024")

# Configuration
app.config["MAX_CONTENT_LENGTH"] = 50 * 1024 * 1024  # 50MB max upload
app.config["UPLOAD_FOLDER"] = os.path.join(os.path.dirname(__file__), "uploads")
app.config["ALLOWED_EXTENSIONS"] = {"pptx", "ppt"}

# Ensure upload directory exists
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)


def allowed_file(filename):
    """Check if the uploaded file has an allowed extension."""
    return "." in filename and \
           filename.rsplit(".", 1)[1].lower() in app.config["ALLOWED_EXTENSIONS"]


@app.route("/")
def index():
    """Render the upload/home page."""
    return render_template("index.html")


@app.route("/upload", methods=["POST"])
def upload_ppt():
    """
    Handle PowerPoint file upload.
    Validates the file, extracts text, and returns file info for preview.
    """
    # Check if file was uploaded
    if "file" not in request.files:
        return jsonify({"success": False, "error": "No file was uploaded."}), 400

    file = request.files["file"]

    # Check if file is empty
    if file.filename == "":
        return jsonify({"success": False, "error": "No file selected."}), 400

    # Validate file extension
    if not allowed_file(file.filename):
        return jsonify({
            "success": False,
            "error": "Invalid file format. Please upload a .pptx or .ppt file."
        }), 400

    try:
        # Secure the filename and save
        filename = secure_filename(file.filename)
        unique_filename = f"{uuid.uuid4().hex}_{filename}"
        file_path = os.path.join(app.config["UPLOAD_FOLDER"], unique_filename)
        file.save(file_path)

        # Extract text from PowerPoint
        ppt_data = extract_text_from_ppt(file_path)

        # Generate text preview for display
        text_preview = get_text_preview(ppt_data["text"], max_length=800)

        # Generate a unique quiz ID and store file info in session
        quiz_id = uuid.uuid4().hex
        session["quiz_id"] = quiz_id
        session["file_path"] = file_path
        session["ppt_info"] = {
            "filename": filename,
            "slide_count": ppt_data["slide_count"],
            "word_count": ppt_data["word_count"],
            "text_preview": text_preview
        }

        return jsonify({
            "success": True,
            "quiz_id": quiz_id,
            "ppt_info": {
                "filename": filename,
                "slide_count": ppt_data["slide_count"],
                "word_count": ppt_data["word_count"],
                "text_preview": text_preview
            }
        })

    except ValueError as ve:
        return jsonify({"success": False, "error": str(ve)}), 400
    except Exception as e:
        return jsonify({"success": False, "error": f"Failed to process file: {str(e)}"}), 500


@app.route("/generate", methods=["POST"])
def generate_quiz():
    """
    Generate quiz questions using OpenRouter AI.
    Requires a previous file upload to have extracted text available.
    """
    # Check if file was uploaded first
    if "file_path" not in session or "ppt_info" not in session:
        return jsonify({
            "success": False,
            "error": "No file uploaded. Please upload a PowerPoint file first."
        }), 400

    # Get form data
    data = request.get_json()
    if not data:
        return jsonify({"success": False, "error": "Invalid request data."}), 400

    question_count = data.get("question_count", 5)
    difficulty = data.get("difficulty", "Medium")

    # Validate question count
    try:
        question_count = int(question_count)
        if question_count < 5 or question_count > 30:
            return jsonify({
                "success": False,
                "error": "Question count must be between 5 and 30."
            }), 400
    except (ValueError, TypeError):
        return jsonify({"success": False, "error": "Invalid question count."}), 400

    # Validate difficulty
    valid_difficulties = ["Simple", "Medium", "Complex"]
    if difficulty not in valid_difficulties:
        return jsonify({
            "success": False,
            "error": f"Invalid difficulty. Choose from: {', '.join(valid_difficulties)}"
        }), 400

    try:
        # Get the extracted text from the uploaded file
        file_path = session["file_path"]
        ppt_data = extract_text_from_ppt(file_path)
        extracted_text = ppt_data["text"]

        # Generate questions using OpenRouter AI
        quiz_id = session["quiz_id"]
        result = generate_mcqs(extracted_text, difficulty, question_count)

        if not result["success"]:
            return jsonify({"success": False, "error": result["error"]}), 500

        questions = result["questions"]

        # Save quiz data to persistent storage
        save_quiz(
            quiz_id=quiz_id,
            ppt_info=session["ppt_info"],
            difficulty=difficulty,
            question_count=question_count,
            questions=questions
        )

        # Store quiz metadata in session
        session["difficulty"] = difficulty
        session["question_count"] = question_count

        return jsonify({
            "success": True,
            "quiz_id": quiz_id,
            "question_count": len(questions),
            "message": f"Successfully generated {len(questions)} {difficulty} questions!"
        })

    except ValueError as ve:
        return jsonify({"success": False, "error": str(ve)}), 400
    except Exception as e:
        return jsonify({"success": False, "error": f"Quiz generation failed: {str(e)}"}), 500


@app.route("/quiz")
def quiz_page():
    """Render the interactive quiz page."""
    quiz_id = session.get("quiz_id")

    if not quiz_id:
        return redirect(url_for("index"))

    # Load quiz data
    quiz_data = load_quiz(quiz_id)

    if not quiz_data:
        return redirect(url_for("index"))

    ppt_info = quiz_data.get("ppt_info", {})
    questions = quiz_data.get("questions", [])
    difficulty = quiz_data.get("difficulty", "Medium")

    return render_template(
        "quiz.html",
        quiz_id=quiz_id,
        questions=questions,
        total_questions=len(questions),
        difficulty=difficulty,
        ppt_filename=ppt_info.get("filename", "Unknown")
    )


@app.route("/submit", methods=["POST"])
def submit_quiz():
    """
    Handle quiz submission. Accepts user answers, calculates score,
    and returns results.
    """
    data = request.get_json()
    if not data:
        return jsonify({"success": False, "error": "Invalid request data."}), 400

    user_answers = data.get("answers", {})
    quiz_id = session.get("quiz_id")

    if not quiz_id:
        return jsonify({"success": False, "error": "No active quiz session."}), 400

    # Load quiz data
    quiz_data = load_quiz(quiz_id)

    if not quiz_data:
        return jsonify({"success": False, "error": "Quiz not found. Please generate a new quiz."}), 404

    questions = quiz_data.get("questions", [])

    if not questions:
        return jsonify({"success": False, "error": "No questions found in quiz data."}), 400

    # Calculate score
    score_results = calculate_score(user_answers, questions)
    performance_message = get_performance_message(score_results["percentage"])

    # Store results in session
    session["score_results"] = score_results
    session["performance_message"] = performance_message

    return jsonify({
        "success": True,
        "score": score_results["score"],
        "total": score_results["total"],
        "percentage": score_results["percentage"],
        "performance_message": performance_message
    })


@app.route("/results")
def results_page():
    """Render the results page with detailed feedback."""
    quiz_id = session.get("quiz_id")
    score_results = session.get("score_results")
    performance_message = session.get("performance_message")

    if not quiz_id or not score_results:
        return redirect(url_for("index"))

    quiz_data = load_quiz(quiz_id)

    if not quiz_data:
        return redirect(url_for("index"))

    ppt_info = quiz_data.get("ppt_info", {})
    questions = quiz_data.get("questions", [])
    difficulty = quiz_data.get("difficulty", "Medium")

    return render_template(
        "result.html",
        quiz_id=quiz_id,
        score_results=score_results,
        performance_message=performance_message,
        questions=questions,
        total_questions=len(questions),
        difficulty=difficulty,
        ppt_filename=ppt_info.get("filename", "Unknown")
    )


@app.route("/api/quiz-data")
def get_quiz_data():
    """API endpoint to get quiz questions for the frontend."""
    quiz_id = session.get("quiz_id")

    if not quiz_id:
        return jsonify({"success": False, "error": "No active quiz session."}), 400

    quiz_data = load_quiz(quiz_id)

    if not quiz_data:
        return jsonify({"success": False, "error": "Quiz not found."}), 404

    questions = quiz_data.get("questions", [])

    return jsonify({
        "success": True,
        "questions": questions,
        "total_questions": len(questions)
    })


@app.route("/health")
def health_check():
    """Health check endpoint."""
    return jsonify({"status": "healthy", "app": "AI Quiz Generator"})


# Error handlers
@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return jsonify({"success": False, "error": "Resource not found."}), 404


@app.errorhandler(413)
def request_entity_too_large(error):
    """Handle file too large errors."""
    return jsonify({
        "success": False,
        "error": "File too large. Maximum upload size is 50MB."
    }), 413


@app.errorhandler(500)
def internal_error(error):
    """Handle internal server errors."""
    return jsonify({"success": False, "error": "Internal server error. Please try again."}), 500


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)