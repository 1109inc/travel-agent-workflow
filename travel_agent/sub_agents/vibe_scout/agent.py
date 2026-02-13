from google.adk.agents.llm_agent import Agent
from google.adk.tools import AgentTool
from pydantic import BaseModel, Field
from travel_agent.sub_agents.web_search_agent.agent import web_search_agent
from travel_agent.config import qwen_model
# from google.adk.tools import load_memory
from travel_agent.config import openai_mini
# 1. Define the Schema for Vibe Scout's findings
from google.genai.types import Content, Part
from typing import Optional
from google.adk.agents.callback_context import CallbackContext
async def skip_scout_if_no_data(callback_context: CallbackContext) -> Optional[Content]:
    # Retrieve the extraction results from the session state
    vars = callback_context.state.to_dict().get("extracted_vars", {})
    
    if vars.get("missing_info"):
        print(f"Skipping {callback_context.agent_name}: Architect flagged missing info destination.")
        
        # We return a valid JSON string that matches the VibeScoutOutput schema
        # to prevent the Pydantic parser from crashing.
        return Content(
            parts=[
                Part(text='''{
                    "spots": []
                }''')
            ],
            role="model"
        )
    
    # Return None to let the agent proceed with the LLM call and tools
    return None
class TravelSpot(BaseModel):
    name: str = Field(description="Name of the place")
    region_cluster: str = Field(description="The specific area this belongs to (e.g., 'North Konkan', 'Western Ghats')")
    reason: str = Field(description="Why it matches the vibe")
    suggested_stay: str = Field(description="How many days to spend here (e.g., '2 days')")
    score: int = Field(description="Vibe score 1-10")

class VibeScoutOutput(BaseModel):
    logic_summary: str = Field(description="Briefly explain the geographical logic used for these choices.")
    spots: list[TravelSpot] = Field(description="List of travel spots matching the vibe and duration.")

vibe_scout = Agent(
    model="gemini-2.5-flash",
    name='vibe_scout',
    description='Finds geographically clustered cool places based on vibe.',
    instruction="""
        You are a Vibe Scout with a PhD in Logistics. Your task is to pick spots based on the {extracted_vars.days} available.

        ELASTIC PLANNING RULES:

        Short Trips (1-3 days): Pick 3-4 spots within a single 50km radius. The user should not have to change hotels.

        Medium Trips (4-6 days): Pick 2 distinct clusters (e.g., Mumbai and Lonavala). Ensure the clusters are within 3 hours of each other.

        Long Trips (7+ days): You may pick up to 3 or more clusters in a logical linear path (e.g., Mumbai -> Lonavala -> Nashik).

        STRICT LIMIT: Never suggest a spot that requires more than 4 hours of travel from the previous spot unless you explicitly label it as a 'Travel Day' in the logic summary.

        WORKFLOW:

        Use web_search_agent to check driving times between candidate spots.

        If travel time exceeds 25% of total trip time, discard the outlier and pick a closer spot.
    """,
    before_agent_callback=skip_scout_if_no_data,
    tools=[AgentTool(web_search_agent)],
    output_schema=VibeScoutOutput, 
    output_key="vibe_results"
)