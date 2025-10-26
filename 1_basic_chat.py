from autogen_core.models import UserMessage
from autogen_ext.models.openai import OpenAIChatCompletionClient
import asyncio

from dotenv import load_dotenv

load_dotenv()


async def main():
    client = OpenAIChatCompletionClient(model="gpt-4o-mini")
    result = await client.create(
        [UserMessage(content="What is the capital of Italy?", source="user")]
    )
    print(result)
    await client.close()


if __name__ == "__main__":
    asyncio.run(main())
