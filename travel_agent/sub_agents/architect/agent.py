from google.adk.agents.llm_agent import Agent
# from google.adk.tools import google_search
from pydantic import BaseModel, Field
import logging
from google.adk.agents.callback_context import CallbackContext
from travel_agent.config import qwen_model
from travel_agent.config import openai_mini
from google.adk.tools import load_memory
# async def stop_if_missing(callback_context: CallbackContext):
#     # Get the data the architect just wrote to the state
#     data = callback_context.session.state.get("extracted_vars", {})
    
#     # If info is missing, stop the whole train!
#     if data.get("missing_info"):
#         print("missing info, stopping the train and asking user for clarification")
#         callback_context.end_invocation = True
#     return None
    
# 1. Define the Schema
class ArchitectOutput(BaseModel):
    destination: str = Field(description="The city or country the user wants to visit. Use 'Unknown' if not mentioned.")
    budget: int = Field(description="The total budget in USD as an integer. Use 0 if not mentioned.")
    user_currency: str = Field(description="The currency the user mentioned for their budget. Use 'usd' if not mentioned.")
    days: int = Field(description="The number of days for the trip. Use 0 if not mentioned.")
    vibe: str = Field(description="The style of travel (e.g., luxury, adventure, relaxing).")
    missing_info: bool = Field(description="Set to True ONLY if destination or budget is missing.")
    clarification_message: str = Field(description="If missing_info is True, write a polite question to the user asking for the specific missing details. Otherwise, leave empty.")

# 2. Define the Agent
architect = Agent(
    model="gemini-2.5-flash",
    name='architect',
    description='Extracts MECE travel variables from raw user input.',
    instruction="""
        You are the Entry Architect in a travel planning workflow. 
        Your SOLE responsibility is to extract trip variables.
        convert the given money in dollars, for example if users budget is 5000 rupees you have to convert it to dollar and put budget as 60.
        STRICT RULES:
        1. Parse the user message for: Destination, Budget, Duration, and Vibe.
        2. If 'Destination' or 'Budget' is not clearly stated, set 'missing_info' to true and provide a 'clarification_message'.
        3. Do NOT provide travel advice, itineraries, or search results.
        4. Your output MUST be a valid JSON object matching the ArchitectOutput schema. 
        5. Do not include any text before or after the JSON.
        If variables are missing, use load_memory to check where user lives and put destination as nearby place according to users personality, for example if user is in indore and likes religious places you can set Destination as ujjain and vibe as religious.
    """,
    tools=[load_memory],
    output_schema=ArchitectOutput,
    # after_agent_callback=stop_if_missing,
    output_key="extracted_vars" # 3. The 'Label' for the next agent to find
)