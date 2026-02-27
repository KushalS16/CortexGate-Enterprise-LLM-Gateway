from openai import AsyncOpenAI
from services.api_gateway.core.config import settings
import logging

logger = logging.getLogger(__name__)

client = AsyncOpenAI(
    api_key=settings.openai_api_key,
    timeout=30.0
)

MODEL_PRICING = {
    "gpt-4o-mini": {
        "input": 0.00015 / 1000,
        "output": 0.0006 / 1000,
    }
}


async def generate_completion(prompt: str, model: str, max_tokens: int):
    try:
        response = await client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=max_tokens,
            temperature=0.1,
        )

        message = response.choices[0].message
        usage = response.usage

        pricing = MODEL_PRICING.get(model, {"input": 0, "output": 0})

        cost = (
            usage.prompt_tokens * pricing["input"]
            + usage.completion_tokens * pricing["output"]
        )

        return {
            "content": message.content,
            "prompt_tokens": usage.prompt_tokens,
            "completion_tokens": usage.completion_tokens,
            "total_tokens": usage.total_tokens,
            "model": model,
            "cost_usd": round(cost, 6),
        }

    except Exception as e:
        logger.error(f"LLM error: {str(e)}")
        raise Exception("AI service temporarily unavailable")