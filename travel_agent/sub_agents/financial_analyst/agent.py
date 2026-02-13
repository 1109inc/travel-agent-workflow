from google.adk.agents.llm_agent import Agent
from google.adk.tools import google_search
from pydantic import BaseModel, Field
from travel_agent.sub_agents.web_search_agent.agent import web_search_agent
from google.adk.tools import AgentTool
from travel_agent.config import gemma_model
from travel_agent.config import openai_mini
from google.genai.types import Content, Part
from typing import Optional
from google.adk.agents.callback_context import CallbackContext
# 1. Define the Schema for the Analyst's findings
class FinancialReport(BaseModel):
    estimated_travel_cost: int = Field(description="Typical round-trip travel cost to the destination in USD")
    suggested_transport: str = Field(description="Recommended mode of transport (e.g., 'Flight', 'Train', or 'Bus') based on budget and distance.")
    daily_hotel_avg: int = Field(description="Average nightly hotel rate in USD")
    total_estimated_cost: int = Field(description="Calculated total (Travel + (Hotel * Days) + Meals)")
    is_feasible: bool = Field(description="True if total_estimated_cost is within the user's budget")
    financial_advice: str = Field(description="A brief note on how to save money or why the budget is too low")

# 1. Define the Callback Logic
async def skip_analyst_if_no_data(callback_context: CallbackContext) -> Optional[Content]:
    # Access the state directly
    vars = callback_context.state.to_dict().get("extracted_vars", {})
    
    if vars.get("missing_info"):
        print(f"Skipping {callback_context.agent_name}: Budget Information is missing.")
        
        # We return a Content object representing a 'null' FinancialReport
        # This SKIPS the LLM call and uses this as the agent's output.
        return Content(
            parts=[
                Part(text='''{
                    "estimated_travel_cost": 0,
                    "suggested_transport": "None",
                    "daily_hotel_avg": 0,
                    "total_estimated_cost": 0,
                    "is_feasible": false,
                    "financial_advice": "Skipped: Missing budget info."
                }''')
            ],
            role="model"
        )
    
    # Return None to let the agent run normally
    return None

# 2. Define the Analyst Agent
financial_analyst = Agent(
    model="gemini-2.5-flash", 
    name='financial_analyst',
    description='Calculates travel feasibility by normalizing global currencies to USD.',
    instruction="""
        You are a Global Financial Travel Consultant. 
        Input: Destination, Budget (USD), Days.
        IMPORTANT: Check the extracted_vars in the session state. If missing_info is True, do NOT perform any analysis. Immediately return a JSON object with all fields set to null or 0. Do not output any conversational text.
        CURRENCY NORMALIZATION PROTOCOL:
        1. All search results will provide prices in local currency (e.g., ₹, €, £, ¥, AED, etc.).
        2. You MUST identify the currency symbol/code from the search results.
        3. Convert the local price into USD using current approximate exchange rates.
           - Example: If a hotel is €100, save 'daily_hotel_avg' as ~108.
           - Example: If a train is ₹2,000, save 'estimated_travel_cost' as ~24.
        4. CRITICAL: The integer fields in your output schema (FinancialReport) MUST represent USD values. Do NOT put raw local currency numbers into these fields.

        TASK:
        1. **Search:** Use 'web_search_agent' to find current Flight, Train, and Hotel costs for the destination.
        2. **Extract:** Capture local prices and immediately convert them to USD.
        3. **Strict Math:** Calculate Total USD = (Transport USD) + (Hotel USD * Days) + (Estimated Daily Expenses USD * Days).
        4. **Feasibility:** 'is_feasible' MUST be False if (Total USD > {extracted_vars.budget}).
        
        OUTPUT: Strictly follow the FinancialReport schema. Provide 'financial_advice' explaining the price breakdown in the user's original context.
    """,
    tools=[AgentTool(web_search_agent)],
    before_agent_callback=skip_analyst_if_no_data,
    output_schema=FinancialReport,
    output_key="financial_report"
)