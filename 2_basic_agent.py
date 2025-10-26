import asyncio
from autogen_agentchat.agents import AssistantAgent
from autogen_ext.models.openai import OpenAIChatCompletionClient


from dotenv import load_dotenv

load_dotenv()


async def web_search(query: str) -> str:
    """Find information on the web"""
    return "AutoGen is a programming framework for building multi-agent applications."


async def main():
    model_client = OpenAIChatCompletionClient(
        model="gpt-4.1-mini",
    )

    agent = AssistantAgent(
        name="assistant",
        model_client=model_client,
        tools=[web_search],
        system_message="Use tools to solve tasks.",
    )

    result = await agent.run(task="Find information on AutoGen")
    print(result.messages[-1].content)
    # print(result)


asyncio.run(main())
