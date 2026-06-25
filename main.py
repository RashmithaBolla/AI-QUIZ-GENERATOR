"""
AI Quiz Generator - Application Entry Point
Run this file to start the Flask web application.

Usage:
    python main.py

The server will start at http://localhost:5000
"""

import sys
import os

# Add the project directory to Python path for proper imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app


if __name__ == "__main__":
    print("=" * 60)
    print("  AI Quiz Generator")
    print("  Transform PowerPoint Slides into AI-Powered Quizzes")
    print("=" * 60)
    print()
    print("  Starting server...")
    print("  Open http://localhost:5000 in your browser")
    print()
    print("  Press CTRL+C to stop the server")
    print("=" * 60)
    print()

    # Run the Flask application
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True,
        threaded=True
    )