import asyncio
from autogen_agentchat.ui import Console
from autogen_agentchat.teams import RoundRobinGroupChat
from autogen_ext.models.openai import OpenAIChatCompletionClient
from autogen_ext.agents.web_surfer import MultimodalWebSurfer

from dotenv import load_dotenv

load_dotenv()

web_surfer_agent = MultimodalWebSurfer(
    name="MultimodalWebSurfer",
    model_client=OpenAIChatCompletionClient(model="gpt-4o-mini"),
    headless=False,
)

agent_team = RoundRobinGroupChat([web_surfer_agent], max_turns=3)


async def main() -> None:
    # Run the team and stream messages to the console
    stream = agent_team.run_stream(
        task="Navigate to the Agentic AI wikipedia page and summarize it."
    )
    await Console(stream)
    # Close the browser controlled by the agent
    await web_surfer_agent.close()


asyncio.run(main())
