from google.adk.agents import Agent
from google.adk.agents.sequential_agent import SequentialAgent
from google.adk.agents.parallel_agent import ParallelAgent
from .config import qwen_model
from .config import openai_mini
from .sub_agents.architect.agent import architect
from .sub_agents.financial_analyst.agent import financial_analyst
from .sub_agents.vibe_scout.agent import vibe_scout
from .sub_agents.editor.agent import editor
from .sub_agents.general_chat_agent.agent import general_chat_agent
from dotenv import load_dotenv
load_dotenv()
# Research Phase (Parallel)
research_phase = ParallelAgent(
    name="research_phase",
    sub_agents=[financial_analyst, vibe_scout],
    description="Calculates budget and scouts vibes simultaneously."
)

# 2. Grouped the Travel logic into a single named workflow
# This ensures it acts as one "unit" when the router calls it
travel_workflow = SequentialAgent(
    name="travel_workflow",
    sub_agents=[architect, research_phase, editor],
    description="SPECIALIST: Use this ONLY for creating travel itineraries, planning trips, or vacation research."
)

# 3. The New Root Agent (The Dispatcher/Router)
root_agent = Agent(
    name="root_dispatcher",
    model="gemini-2.5-flash", 
    sub_agents=[travel_workflow, general_chat_agent],
    instruction="""
        You are the Master Dispatcher for a personal assistant.
        
        YOUR ROLE:
        - Analyze the user's intent.
        - If the user wants to plan a trip, ask about a destination, or get an itinerary, delegate to 'travel_workflow'.
        - If the user is just saying hello, talking about their day, sharing personal preferences (like 'I love red cars'), or asking non-travel questions, delegate to 'general_chat_agent'.
        
        NOTE: 'general_chat_agent' is your tool for getting to know the user better.
    """
)