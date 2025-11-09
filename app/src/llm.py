import asyncio
import random
from uuid import uuid4

from langchain_core.language_models.fake_chat_models import FakeListChatModel
from langchain_core.messages import AIMessage
from langchain_core.messages.ai import UsageMetadata


class MockLLM(FakeListChatModel):
    """A mock LLM for testing purposes."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, responses=[], **kwargs)

    def invoke(self, *args, **kwargs) -> str:
        self.i += 1
        response_uuid = str(uuid4())
        input_tokens = random.randint(10, 100)
        output_tokens = random.randint(10, 100)
        total_tokens = input_tokens + output_tokens
        return AIMessage(
            content=f"Mock response {self.i} {response_uuid}",
            usage_metadata=UsageMetadata(
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                total_tokens=total_tokens,
                input_token_details={},
                output_token_details={},
            ),
        )

    async def ainvoke(self, *args, **kwargs) -> str:
        await asyncio.sleep(random.uniform(1, 5))
        return self.invoke(*args, **kwargs)
