# mistral_api.py
from fastapi import FastAPI
from pydantic import BaseModel
from llama_cpp import Llama

app = FastAPI()

# Load your GGUF model (adjust n_ctx if needed)
llm = Llama(
    model_path="./mistral-7b-instruct-v0.1.Q4_K_M.gguf",
    n_ctx=2048,
    n_threads=8,    # Adjust based on your CPU
    n_batch=512
)

class PromptRequest(BaseModel):
    prompt: str

@app.post("/generate")
def generate_text(req: PromptRequest):
    output = llm(
        req.prompt,
        max_tokens=512,
        stop=["</s>", "###", "User:"]
    )
    return {"response": output["choices"][0]["text"].strip()}
