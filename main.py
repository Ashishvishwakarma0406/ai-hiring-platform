import streamlit as st
from llama_cpp import Llama
import re
import json

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="AI Hiring Assistant",
    page_icon="🤖",
    layout="centered",
)

# --- AI MODEL LOADING (with Caching) ---
@st.cache_resource
def load_llm():
    """
    Loads the Llama model from a local file and caches it.
    This function runs only once when the app starts.
    """
    try:
        # IMPORTANT: Make sure the model file is in the same directory as this script,
        # or provide the full path to the model.
        return Llama(
            model_path="./mistral-7b-instruct-v0.1.Q4_K_M.gguf",
            n_ctx=2048,
            n_threads=8,
            n_batch=512,
            verbose=False # Set to True for more detailed model loading output
        )
    except Exception as e:
        # Using st.exception to show a more detailed error in the app UI
        st.exception(f"Error loading the model: {e}")
        return None

llm = load_llm()

# --- REAL LLM API FUNCTION ---
def generate_tech_questions(tech_stack: str):
    """
    Calls the loaded Llama model to generate a mix of interview questions.
    """
    if llm is None:
        return [{"type": "error", "content": "Model not loaded. Please check the model path and restart."}]

    prompt = f"""
You are an expert technical interviewer. Your task is to generate 5 interview questions for a candidate skilled in: {tech_stack}.
Create a mix of question types: Multiple Choice (mcq), Descriptive (descriptive), and Coding (code).

Return the output as a single, valid JSON array of objects. Each object must have a "type", "question", and for MCQs, an "options" array.

Example format:
[
  {{
    "type": "mcq",
    "question": "What is the primary purpose of a virtual environment in Python?",
    "options": ["To isolate project dependencies", "To speed up code execution", "To share code online", "To format code automatically"]
  }},
  {{
    "type": "descriptive",
    "question": "Explain the difference between state and props in React."
  }},
  {{
    "type": "code",
    "question": "Write a Python function to find the second-largest number in a list."
  }}
]
"""
    try:
        output = llm(
            prompt,
            max_tokens=1024, # tokens for JSON format
            stop=["</s>", "###", "User:"],
            temperature=0.7
        )
        response_text = output["choices"][0]["text"].strip()

        # Clean and parse the JSON response
        json_match = re.search(r'\[.*\]', response_text, re.DOTALL)
        if json_match:
            questions = json.loads(json_match.group(0))
            return questions
        else:
            # This is the fallback if the model's output doesn't contain a JSON array
            return [{"type": "error", "content": "The model did not return questions in the expected JSON format."}]

    except Exception as e:
        return [{"type": "error", "content": f"An error occurred while generating questions: {e}"}]


# --- SESSION STATE INITIALIZATION ---
def initialize_state():
    if 'stage' not in st.session_state:
        st.session_state.stage = 'GREETING'
    if 'candidate_info' not in st.session_state:
        st.session_state.candidate_info = {}
    if 'tech_questions' not in st.session_state:
        st.session_state.tech_questions = []
    if 'question_index' not in st.session_state:
        st.session_state.question_index = 0
    if 'answers' not in st.session_state:
        st.session_state.answers = []

initialize_state()

# --- VALIDATION FUNCTIONS ---
def is_valid_email(email):
    # A simple regex for email validation
    return re.match(r"[^@]+@[^@]+\.[^@]+", email)

def is_valid_phone(phone):
    # Checks if the phone number is exactly 10 digits
    return phone.isdigit() and len(phone) == 10

# --- UI COMPONENTS ---

# Header
st.title("🤖 AI Hiring Assistant")

# Sidebar for Progress Tracking
with st.sidebar:
    st.header("Screening Progress")
    stages = ["Info", "Tech Stack", "Questions", "End"]
    stage_mapping = {
        "GREETING": "Info", "INFO": "Info", "TECH_STACK": "Tech Stack",
        "QUESTIONS": "Questions", "END": "End"
    }
    current_stage_display = stage_mapping.get(st.session_state.stage, "Info")
    current_stage_index = stages.index(current_stage_display)
    for i, stage in enumerate(stages):
        st.write(f"✅ {stage}" if i < current_stage_index else
                 f"➡️ **{stage}**" if i == current_stage_index else f"⬜ {stage}")

# --- CONVERSATION FLOW MANAGEMENT ---

# Stage 0: GREETING
if st.session_state.stage == 'GREETING':
    st.write("Hi! I’m the AI Hiring Assistant. I’ll help guide you through a quick tech screening to start.")
    if st.button("Start Screening"):
        st.session_state.stage = 'INFO'
        st.rerun()

# Stage 1: INFO COLLECTION
if st.session_state.stage == 'INFO':
    st.header("1. Candidate Information")
    with st.form(key="info_form"):
        info = {
            "Full Name": st.text_input("Full Name"),
            "Email Address": st.text_input("Email Address"),
            "Phone Number": st.text_input("Phone Number"),
            "Years of Experience": st.selectbox("Years of Experience", ["<1 Year", "1-3 Year", "3-5 Year", "5-10 Year", "10+ Year"]),
            "Desired Position(s)": st.text_input("Desired Position(s)"),
            "Current Location": st.text_input("Current Location"),
        }
        submitted = st.form_submit_button("Submit Information")
        if submitted:
            if not all(info.values()):
                st.error("Please fill out all fields.")
            elif not is_valid_email(info["Email Address"]):
                st.error("Please enter a valid email address.")
            elif not is_valid_phone(info["Phone Number"]):
                st.error("Please enter a valid 10-digit phone number.")
            else:
                st.session_state.candidate_info.update(info)
                st.session_state.stage = 'TECH_STACK'
                st.rerun()

# Stage 2: TECH STACK
if st.session_state.stage == 'TECH_STACK':
    st.header("2. Technical Skills")
    tech_stack = st.text_area(
        "Please list your primary technical skills (e.g., Python, React, SQL, AWS, Docker).", height=150
    )
    if st.button("Submit Tech Stack"):
        if tech_stack:
            st.session_state.candidate_info['Tech Stack'] = tech_stack
            
            with st.spinner("Generating personalized technical questions..."):
                questions = generate_tech_questions(tech_stack)
            
            # FIX: Check for errors immediately after generation, before changing stage
            if questions and questions[0].get("type") == "error":
                st.error(f"Failed to generate questions: {questions[0].get('content')}")
                # We don't rerun or change stage, allowing the user to try again or modify input
            else:
                st.session_state.tech_questions = questions
                st.session_state.stage = 'QUESTIONS'
                st.rerun()
        else:
            st.warning("Please enter your tech stack.")

# Stage 3: INTERACTIVE QUESTIONS
if st.session_state.stage == 'QUESTIONS':
    st.header("3. Technical Questions")
    q_index = st.session_state.question_index
    questions = st.session_state.tech_questions

    if q_index < len(questions):
        current_q = questions[q_index]
        q_type = current_q.get("type")
        
        with st.form(key=f"question_form_{q_index}"):
            st.markdown(f"**Question {q_index + 1}:** {current_q.get('question', 'N/A')}")
            
            answer = None
            if q_type == "mcq":
                answer = st.radio("Choose one:", options=current_q.get("options", []), key=f"mcq_{q_index}", label_visibility="collapsed")
            elif q_type == "descriptive":
                answer = st.text_area("Your answer:", key=f"desc_{q_index}", height=150)
            elif q_type == "code":
                answer = st.text_area("Your code solution:", key=f"code_{q_index}", height=200)
            
            # FIX: The error check is now handled before this stage, so this is safe.
            submit_answer = st.form_submit_button("Submit Answer")
            if submit_answer:
                st.session_state.answers.append({"question": current_q.get('question'), "answer": answer})
                st.session_state.question_index += 1
                st.rerun()
    else:
        st.session_state.stage = 'END'
        st.rerun()

# Stage 4: CONCLUSION
if st.session_state.stage == 'END':
    st.header("Screening Complete!")
    st.success("Thank you for completing the screening. Our team will review your inputs and get back to you soon!")
    st.balloons()

    st.subheader("Optional: Upload Your Resume")
    st.file_uploader("Upload Resume", type=['pdf', 'docx'], label_visibility="collapsed")

    with st.expander("Review Your Submitted Information & Responses"):
        st.subheader("Candidate Details")
        st.json(st.session_state.candidate_info)
        st.write("---")
        st.subheader("Technical Responses")
        for i, response in enumerate(st.session_state.answers):
            st.markdown(f"**Q{i+1}:** {response['question']}")
            # This logic correctly handles displaying the text_area input as code
            if isinstance(response['answer'], str) and "\n" in response['answer']:
                 st.code(response['answer'], language='python')
            else:
                st.markdown(f"**A:** {response['answer']}")
            st.write("---")
