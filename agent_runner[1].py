import os, json
from dotenv import load_dotenv
from azure.identity import ClientSecretCredential
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import FunctionTool, ToolSet
from get_weather import get_weather
from typing import Callable, Set, Any

load_dotenv()

user_functions: Set[Callable[..., Any]] = {get_weather}

credential = ClientSecretCredential(
    tenant_id=os.getenv("TENANT_ID"),
    client_id=os.getenv("CLIENT_ID"),
    client_secret=os.getenv("CLIENT_SECRET")
)

project_client = AIProjectClient.from_connection_string(
    credential=credential,
    conn_str=os.environ["PROJECT_CONNECTION_STRING"]
)

functions = FunctionTool(user_functions)
toolset = ToolSet()
toolset.add(functions)

agent = project_client.agents.create_agent(
    model="gpt-4o-mini",
    name="weather-agent",
    instructions="You are a helpful assistant that gives weather updates.",
    toolset=toolset,
)

thread = project_client.agents.create_thread()

while True:
    user_input = input("You: ")
    if user_input.lower() in ["exit", "quit"]:
        break

    project_client.agents.create_message(
        thread_id=thread.id,
        role="user",
        content=user_input,
    )

    run = project_client.agents.create_and_process_run(thread_id=thread.id, agent_id=agent.id)

    if run.status == "failed":
        print("Agent failed:", run.last_error)
        break

    messages = project_client.agents.list_messages(thread_id=thread.id)
    reply = messages.data[0].content[0].text.value
    print(f"Agent: {reply}")
