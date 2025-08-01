import requests
import random

def generate_tech_questions(tech_stack: str):
    """
    Calls the local FastAPI Mistral model to generate interview questions based on a tech stack.
    Adds metadata to each question such as question type.
    """
    prompt = f"""
You are a technical interviewer. Generate 5 short and relevant technical interview questions for a candidate skilled in:
{tech_stack}
Return only the questions as a numbered list (1. ... 2. ... etc), with no explanation.
"""
    try:
        response = requests.post(
            "http://127.0.0.1:8000/generate",  #  FastAPI local endpoint
            json={"prompt": prompt},
            timeout=30
        )
        response.raise_for_status()
        output = response.json().get("response", "")

        # Extract numbered questions
        questions = [line.strip()[3:] for line in output.split("\n") if line.strip() and line.strip()[0].isdigit()]

        # Randomly assign type to each question
        types = ["descriptive", "mcq", "code"]
        question_data = [
            {
                "question": q,
                "type": random.choice(types)
            }
            for q in questions[:5]
        ]
        return question_data if question_data else [{"question": "⚠️ No questions generated.", "type": "fallback"}]

    except Exception as e:
        return [{"question": f"⚠️ Error generating questions: {e}", "type": "error"}]
