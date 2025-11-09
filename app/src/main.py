import os
import random
import uuid
from logging import INFO, getLogger
from typing import Annotated

from fastapi import Depends, FastAPI
from fastapi.responses import JSONResponse
from langchain_core.language_models.chat_models import SimpleChatModel
from langchain_core.messages import AIMessage
from langchain_core.messages.ai import UsageMetadata
from opentelemetry import metrics
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.langchain import LangchainInstrumentor

from .az_monitor_metric_exporter import patched_configure_azure_monitor
from .llm import MockLLM

os.environ["APPLICATIONINSIGHTS_METRIC_NAMESPACE_OPT_IN"] = "true"

patched_configure_azure_monitor(
    connection_string=os.getenv("APPLICATIONINSIGHTS_CONNECTION_STRING"),
    logger_name="container_apps_logger",
)

logger = getLogger("container_apps_logger")
logger.setLevel(INFO)

meter = metrics.get_meter_provider().get_meter("llm.io.meter")

llm_input_token_usage = meter.create_histogram(
    "llm.input.token.usage",
    description="Input token usage per LLM invocation",
    unit="1",
)
llm_output_token_usage = meter.create_histogram(
    "llm.output.token.usage",
    description="Output token usage per LLM invocation",
    unit="1",
)

user_id_poll = [str(uuid.uuid4()) for _ in range(10)]
app = FastAPI(
    title="Monitoring Container Apps API",
    description="A simple FastAPI application",
    version="1.0.0",
)
FastAPIInstrumentor.instrument_app(app)
LangchainInstrumentor().instrument()


async def get_logged_user_id() -> str:
    return random.choice(user_id_poll)


async def get_llm() -> SimpleChatModel:
    return MockLLM()


@app.get("/")
async def root(
    user_id: Annotated[str, Depends(get_logged_user_id)],
    llm: Annotated[SimpleChatModel, Depends(get_llm)],
):
    model_message: AIMessage = await llm.ainvoke()
    metadata: UsageMetadata = model_message.usage_metadata
    if metadata:
        metric_attributes = {
            "user_id": user_id,
        }
        input_tokens = metadata["input_tokens"]
        output_tokens = metadata["output_tokens"]

        llm_input_token_usage.record(
            input_tokens,
            metric_attributes,
        )
        llm_output_token_usage.record(
            output_tokens,
            metric_attributes,
        )
        logger.info(
            f"user id: {user_id}, input tokens: {input_tokens}, output tokens: {output_tokens}"
        )
    return JSONResponse(
        content={
            "message": model_message.content,
            "metadata": model_message.usage_metadata,
        }
    )


@app.get("/health")
async def health_check():
    """
    Health check endpoint for monitoring.
    """
    return JSONResponse(content={"status": "healthy"})
