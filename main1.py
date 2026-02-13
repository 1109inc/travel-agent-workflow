from fastapi import FastAPI
from google.adk.runners import Runner
from google.adk.sessions import DatabaseSessionService
# FIXED: Updated import for Vertex AI Memory Bank
from google.adk.memory import VertexAiMemoryBankService 
from travel_agent.agent import root_agent
from google.genai.types import Content, Part
import time
import logging
import os
from dotenv import load_dotenv
from pathlib import Path

# 1. Define the path to the folder containing the .env file
# This creates an absolute path to folder/.env relative to this script
dotenv_path = Path(__file__).resolve().parent / "folder" / ".env"

# 2. Load the file using the specific path
load_dotenv(dotenv_path=dotenv_path)
# Standard Python logging setup
logging.basicConfig(level=logging.INFO)

db_url = "sqlite+aiosqlite:///C:/Users/praga/Downloads/agent_practice/travel_app/my_agent_data.db"
session_service = DatabaseSessionService(db_url=db_url)
GOOGLE_PROJECT_ID=os.getenv("GOOGLE_PROJECT_ID")
GOOGLE_LOCATION=os.getenv("GOOGLE_LOCATION")
agent_engine_id=os.getenv("VERTEX_AI_AGENT_ENGINE_ID")
GOOGLE_SERVICE_ACCOUNT_BASE64=os.getenv("GOOGLE_SERVICE_ACCOUNT_BASE64")
GOOGLE_API_KEY=os.getenv("GOOGLE_API_KEY")
OPENAI_API_KEY=os.getenv("OPENAI_API_KEY")
print(f"Loaded GOOGLE_PROJECT_ID: {GOOGLE_PROJECT_ID}")
print(f"Loaded GOOGLE_LOCATION: {GOOGLE_LOCATION}")
print(f"Loaded VERTEX_AI_AGENT_ENGINE_ID: {agent_engine_id}")
print(f"Loaded GOOGLE_SERVICE_ACCOUNT_BASE64: {GOOGLE_SERVICE_ACCOUNT_BASE64[:30]}")
print(f"Loaded GOOGLE_API_KEY: {GOOGLE_API_KEY[:30]}")
print(f"Loaded OPENAI_API_KEY: {OPENAI_API_KEY[:30]}...")
# FIXED: Replaced InMemoryMemoryService with VertexAiMemoryBankService
memory_service = VertexAiMemoryBankService(
    project=GOOGLE_PROJECT_ID,
    location=GOOGLE_LOCATION,
    agent_engine_id=agent_engine_id,
)

APP_NAME = "travel_app"

app = FastAPI()

runner = Runner(
    agent=root_agent,
    session_service=session_service,
    memory_service=memory_service,
    app_name=APP_NAME
)

@app.post("/debug_response")
async def debug_response(user_message: str):
    response = await runner.run_debug(user_message)
    return {"reply": response}

@app.post("/chat")
async def chat(user_message: str, user_id: str = "default_user", session_id: str = None):
    active_session_id = session_id
    
    if active_session_id:
        try:
            await session_service.get_session(
                app_name=APP_NAME,
                user_id=user_id,
                session_id=active_session_id
            )
            print(f"Using existing session: {active_session_id}")
        except Exception:
            print(f"Session {active_session_id} not found. Creating new.")
            active_session_id = None

    if not active_session_id:
        new_session = await session_service.create_session(
            app_name=APP_NAME,
            user_id=user_id,
        )
        active_session_id = new_session.id
        print(f"Created new session: {active_session_id}")

    new_message = Content(role="user", parts=[Part(text=user_message)])
    start_time = time.perf_counter()
    
    events = runner.run(
        user_id=user_id,
        session_id=active_session_id,
        new_message=new_message
    )
    
    final_text = ""
    usage_metadata = None
    for event in events:
        if event.author:
            print(f"--- [Agent: {event.author}] is working ---")
        
        function_calls = event.get_function_calls()
        if function_calls:
            for call in function_calls:
                print(f"!!! [Tool Call]: {call.name} with args: {call.args} !!!")

        if event.is_final_response():
            final_text = event.content.parts[0].text
            usage_metadata = getattr(event, "usage_metadata", None)

    # Triggering the Vertex AI extraction and storage
    try:
        current_session = await session_service.get_session(
            app_name=APP_NAME,
            user_id=user_id,
            session_id=active_session_id
        )
        await memory_service.add_session_to_memory(current_session)
        print(f"Memory updated for session: {active_session_id}")
    except Exception as e:
        print(f"Memory extraction failed: {e}")        

    duration = time.perf_counter() - start_time
    
    return {
        "reply": final_text,
        "Total tokens": usage_metadata.total_token_count if usage_metadata else 0,
        "time_taken_sec": round(duration, 3),
        "session_id": active_session_id
    }

@app.get("/get_user_sessions")
async def get_user_sessions(user_id: str):
    existing_sessions = await session_service.list_sessions(
        app_name=APP_NAME,
        user_id=user_id
    )
    return [s.id for s in existing_sessions.sessions]