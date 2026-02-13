# Travel Agent System

## Folder Structure

```
travel_app/
|__ travel_agent/
    |__ sub_agents/
    |   |__ architect/
    |   |   |__ agent.py
    |   |   |__ __init__.py
    |   |__ financial_analyst/
    |   |   |__ agent.py
    |   |   |__ __init__.py
    |   |__ vibe_scout/
    |   |   |__ agent.py
    |   |   |__ __init__.py
    |   |__ editor/
    |   |   |__ agent.py
    |   |   |__ __init__.py
    |   |__ general_chat_agent/
    |   |   |__ agent.py
    |   |   |__ __init__.py
    |   |__ web_search_agent/
    |       |__ agent.py
    |       |__ __init__.py
    |__ main.py
    |__ main1.py
    |__ README.md
    |__ requirements.txt
    |__ .env.example
    |__ agent.py
    |__ config.py
    |__ __init__.py
```

## Workflow

![alt text](image.png)

## API's

- `/debug_response` returns whole json response from the agent.
- `/chat` returns reply, tokens used, time taken to generate the response and session_id.
- `/get_user_sessions` get all the sessions for a particular user.

## Getting Started

- Open the travel_app folder, create virtual environment using `python -m venv .venv`, then run `pip install -r requirements.txt`
- Run `fastapi dev main.py` and then go to `http://127.0.0.1:8000/docs` where we have swagger UI and we can test our api endpoints.
- We test the **/chat** api by providing `user_id=default_user` and a user_message which is user query.

## Session and memory

- Session represents a single, ongoing interaction between a user and our agent system.
- Memory represents a store of information that might span multiple past sessions or include external data sources.
  It acts as a knowledge base the agent can search to recall information or context beyond the immediate conversation.
- For managing sessions I have used DatabaseSessionService, which stores session data persistently in tables in sqlite database.
- For memory I have used InMemoryMemoryService, it stores session information in the application's memory and performs basic keyword matching for searches. It requires no setup and is best for prototyping and simple testing scenarios where persistence isn't required.
- Wheen we go to the `/chat` endpoint, we can input `user_id`, `user_message` and `session_id`, this is done for debugging purpose to see if the functionality is proper across users and sessions.
- If `session_id` is provided, we go to that session using

```
await session_service.get_session(
                app_name=APP_NAME,
                user_id=user_id,
                session_id=active_session_id
            )
```

- Otherwise a new session is created using

```
 new_session = await session_service.create_session(
            app_name=APP_NAME,
            user_id=user_id,
        )
```
