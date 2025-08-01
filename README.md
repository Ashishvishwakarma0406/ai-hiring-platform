# AI Hiring Assistant Platform

## Project Overview

The AI Hiring Assistant is a chatbot-driven platform designed to streamline the technical interview process. It leverages a locally hosted LLM (Mistral) to generate tailored technical questions based on a candidate's tech stack, and can handle information gathering for candidate screening. The assistant aims to automate and enhance the efficiency of technical interviews for hiring teams.

## Installation Instructions

1. **Clone the repository:**
   ```bash
   git clone <repo-url>
   cd ai-hiring-platform
   ```

2. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Download the Mistral GGUF model:**
   - Place your `mistral-7b-instruct-v0.1.Q4_K_M.gguf` file in the project root directory.

4. **Run the FastAPI server:**
   ```bash
   uvicorn mistral_api:app --reload
   ```

5. **(Optional) Test LLM utilities:**
   - Use `llm_utils.py` functions to generate questions programmatically.

## Usage Guide

- **Start the FastAPI server** as above.
- **Send a POST request** to `http://127.0.0.1:8000/generate` with a JSON payload:
  ```json
  {
    "prompt": "Generate 5 technical questions for a Python developer."
  }
  ```
- **Integrate with your frontend or chatbot** to automate candidate screening and question generation.

## Technical Details

- **Libraries Used:**
  - `fastapi` for API endpoints
  - `uvicorn` as ASGI server
  - `llama-cpp-python` for running the Mistral LLM locally
  - `requests` for internal API calls

- **Model Details:**
  - Mistral 7B Instruct, quantized GGUF format (`Q4_K_M`)
  - Loaded with context window (`n_ctx=2048`), multi-threaded for performance

- **Architecture:**
  - FastAPI backend exposes `/generate` endpoint
  - `llm_utils.py` handles prompt crafting and response parsing
  - Designed for local, private inference (no external API calls)

## Prompt Design

Prompts are carefully crafted to:
- Request concise, relevant, and numbered technical questions
- Avoid explanations or extraneous output
- Enable easy parsing and metadata assignment (e.g., question type)
- Support both information gathering and technical assessment

## Challenges & Solutions

- **Challenge:** Ensuring the LLM returns only questions in a parseable format.
  - **Solution:** Prompt explicitly for a numbered list with no explanations, and robustly parse responses.

- **Challenge:** Running large models efficiently on local hardware.
  - **Solution:** Use quantized GGUF models and tune threading/batching parameters for optimal performance.

- **Challenge:** Assigning question types (MCQ, code, descriptive) without manual curation.
  - **Solution:** Random assignment for demo purposes, with potential for future LLM-based classification.
