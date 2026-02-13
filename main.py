from fastapi import FastAPI, Request
from fastapi import FastAPI, UploadFile, File, HTTPException
import pandas as pd
from sqlalchemy import create_engine
import io
import requests
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.adk.sessions import DatabaseSessionService
from google.adk.memory import InMemoryMemoryService
from travel_agent.agent import root_agent
from google.genai.types import Content, Part
from travel_agent.sub_agents.architect.agent import architect
from travel_agent.sub_agents.financial_analyst.agent import financial_analyst
from travel_agent.sub_agents.vibe_scout.agent import vibe_scout
from travel_agent.sub_agents.editor.agent import editor
from travel_agent.agent import root_agent
import time
import logging

# Standard Python logging setup
logging.basicConfig(level=logging.INFO)
db_url="sqlite+aiosqlite:///C:/Users/praga/Downloads/agent_practice/travel_app/my_agent_data.db"
session_service=DatabaseSessionService(db_url=db_url)
memory_service=InMemoryMemoryService()
APP_NAME="travel_app"

app=FastAPI()
runner = Runner(
    agent=root_agent,
    session_service=session_service,
    memory_service=memory_service,
    app_name=APP_NAME
    )
@app.post("/debug_response")
async def debug_response(user_message: str):
    response = await runner.run_debug(user_message)
    return {"reply":response}
@app.post("/chat")
async def chat(user_message: str, user_id: str = "default_user", session_id: str = None):
    # 1. Logic: Use provided session or create a new one immediately
    active_session_id = session_id
    
    if active_session_id:
        try:
            # Check if the session exists in the service
            await session_service.get_session(
                app_name=APP_NAME,
                user_id=user_id,
                session_id=active_session_id
            )
            print(f"Using existing session: {active_session_id}")
        except Exception:
            # If the ID doesn't exist (e.g. server restarted), force a new one
            print(f"Session {active_session_id} not found. Creating new.")
            active_session_id = None

    # 2. No session_id provided OR the one provided was invalid/not found
    if not active_session_id:
        new_session = await session_service.create_session(
            app_name=APP_NAME,
            user_id=user_id,
        )
        active_session_id = new_session.id
        print(f"Created new session: {active_session_id}")

    # 3. Standard ADK Running Logic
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
    try:
        current_session=await session_service.get_session(
            app_name=APP_NAME,
            user_id=user_id,
            session_id=active_session_id
        )
        await memory_service.add_session_to_memory(current_session)
        print(f"Memory updated for session: {active_session_id}")
    except Exception as e:
        print(f"Memory extraction failed: {e}")        
    end_time = time.perf_counter()
    duration = end_time - start_time
    
    return {
        "reply": final_text,
        "Total tokens": usage_metadata.total_token_count if usage_metadata else 0,
        "time_taken_sec": round(duration, 3),
        "session_id": active_session_id
    }
@app.get("/get_user_sessions")
async def get_user_sessions(user_id: str):
    # 1. Fetch the list of sessions
    existing_sessions = await session_service.list_sessions(
        app_name=APP_NAME,
        user_id=user_id
    )
    
    # 2. Extract just the IDs from the session objects
    # existing_sessions.sessions is a list of Session objects
    return [s.id for s in existing_sessions.sessions]
@app.get("/get_location")
async def get_location(request: Request, ip: str = None):
    user_ip = ip or request.client.host
    # user_ip = request.headers.get("x-forwarded-for", "").split(",")[0]
    url = f"http://ip-api.com/json/{user_ip}"
    data = requests.get(url, timeout=3).json()
    if data.get("status") != "success":
        return {"error": data.get("message", "lookup failed")}

    return data