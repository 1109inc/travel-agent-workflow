from google.adk.agents import Agent
from google.adk.tools import google_search
web_search_agent = Agent(
    model='gemini-2.5-flash',
    name='web_search_agent',
    description='Agent that can perform web searches using Google Search tool.',
    instruction='you are a helpful assistant that can use the following tools - google_search',
    tools=[google_search],
)