import asyncio
import base64
import time
from typing import Sequence

from autogen_agentchat.agents import AssistantAgent, BaseChatAgent
from autogen_agentchat.base import Response
from autogen_agentchat.messages import BaseChatMessage, TextMessage
from autogen_agentchat.teams import DiGraphBuilder, GraphFlow
from autogen_core import CancellationToken
from autogen_ext.models.openai import OpenAIChatCompletionClient

from dotenv import load_dotenv

import gemini_utils

load_dotenv()

client = OpenAIChatCompletionClient(model="gpt-4.1-nano")

IdeaAgent = AssistantAgent(
    name="IdeaAgent",
    model_client=client,
    system_message=(
        "You are a video idea generator for short viral videos (8s). "
        "Given a topic, generate a concise, video idea with a title, description, and tags."
    ),
)

PromptAgent = AssistantAgent(
    name="PromptAgent",
    model_client=client,
    system_message=(
        "You are a prompt engineer for Vertex Veo 3. "
        "Given the script, generate a concise text prompt (<1000 chars) describing visuals, mood, camera, and pacing."
    ),
)


class VideoAgent(BaseChatAgent):
    """A custom agent that generates videos using Vertex AI Veo."""

    @property
    def produced_message_types(self) -> Sequence[type[BaseChatMessage]]:
        return (TextMessage,)

    async def on_reset(self, cancellation_token: CancellationToken) -> None:
        pass

    async def on_messages(self, messages: Sequence[BaseChatMessage], ctx):
        prompt = messages[-1].content.strip()
        print(f"[VideoAgent] Received prompt:\n{prompt}...\n")
        try:
            operation_id = gemini_utils.make_api_request(prompt)
            print(f"Success! Operation ID: {operation_id}")
            print("Checking operation status...")
            operation = gemini_utils.check_operation_status(operation_id)
            if operation and operation.get("done"):
                print("Video generation completed successfully!")

                # Get the base64 encoded video data
                video_data_b64 = operation["response"]["videos"][0][
                    "bytesBase64Encoded"
                ]

                # Decode the base64 data
                video_data = base64.b64decode(video_data_b64)

                file_name = f"videos/generated_video_{time.time()}.mp4"

                # Save as binary video file
                with open(
                    file_name,
                    "wb",
                ) as f:
                    f.write(video_data)

                print("Video saved as videos folder")
                response_message = TextMessage(
                    content=f"Video generated successfully and saved as {file_name}",
                    source=self.name,
                )

                return Response(chat_message=response_message)
        except Exception as e:
            return Response(
                chat_message=f"❌ Video generation failed: {e}",
            )


VideoGenAgent = VideoAgent(
    name="VideoAgent",
    description="A custom agent that generates videos using Vertex AI Veo.",
)

builder = DiGraphBuilder()

builder.add_node(IdeaAgent)
builder.add_node(PromptAgent)
builder.add_node(VideoGenAgent)

builder.add_edge(IdeaAgent, PromptAgent)
builder.add_edge(PromptAgent, VideoGenAgent)

graph = builder.build()

flow = GraphFlow(participants=builder.get_participants(), graph=graph)


async def run_workflow(topic: str):
    print(f"🚀 Starting viral video workflow for topic: {topic}\n")
    result = await flow.run(task=f"Create a viral short-video concept about: {topic}")

    print("\n========= SUMMARY =========")
    for msg in result.messages:
        print(f"[{msg.source}] → {msg.content}\n")


topic = "Cat and dog talking to each other"
asyncio.run(run_workflow(topic))
