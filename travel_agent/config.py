from google.adk.models.lite_llm import LiteLlm
import os
from dotenv import load_dotenv
from pathlib import Path

# 1. Define the path to the folder containing the .env file
# This creates an absolute path to folder/.env relative to this script
dotenv_path = Path(__file__).resolve().parent / "folder" / ".env"

# 2. Load the file using the specific path
load_dotenv(dotenv_path=dotenv_path)
OPENAI_API_KEY=os.getenv("OPENAI_API_KEY")
GOOGLE_SERVICE_ACCOUNT_BASE64=os.getenv("GOOGLE_SERVICE_ACCOUNT_BASE64")
# 1. Define the model connection (pointing to local Ollama)
gemma_model = LiteLlm(model="ollama_chat/gemma2:2b", api_base="http://localhost:11434")
qwen_model = LiteLlm(model="ollama_chat/qwen2.5:7b-instruct", api_base="http://localhost:11434")
openai_mini = LiteLlm(model="openai/gpt-4o-mini",api_key=OPENAI_API_KEY)
