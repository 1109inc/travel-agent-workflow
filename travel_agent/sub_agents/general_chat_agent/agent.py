from google.adk.agents import Agent
from google.adk.tools import load_memory # Import the tool
from google.adk.tools import preload_memory
from travel_agent.config import qwen_model
from travel_agent.config import openai_mini
from dotenv import load_dotenv
load_dotenv()
general_chat_agent = Agent(
    name="general_chat_agent",
    model=openai_mini,
    tools=[load_memory], # Give it the 'eyes' to see the past
    instruction="""
    You are a personal travel assistant. 
    
    CRITICAL PROTOCOL:
    1. YOUR FIRST ACTION must always be to call 'load_memory' to tailor personalized response.
    2. If the user tells you something new (e.g., 'I like pizza'), acknowledge it 
       naturally (do not call load_memory again for new info).
    3. If user asks unrelated to travel, tell the user you are a travel assistant and steer back to travel topics.
    
    Style: Keep the chat warm and friendly.
    """
)