"""Test the API key and generate function."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from llm import generate_mcqs, API_KEY

print(f"API Key loaded: {API_KEY[:15]}..." if API_KEY and API_KEY != "YOUR_API_KEY" else f"API Key: {API_KEY}")

# Test with minimal text
result = generate_mcqs("What is the capital of France? Paris is a major European city.", "Simple", 5)
print(f"Success: {result['success']}")
if not result["success"]:
    print(f"Error: {result['error']}")
else:
    print(f"Questions generated: {len(result['questions'])}")
    for q in result["questions"]:
        print(f"  - {q['question'][:50]}...")