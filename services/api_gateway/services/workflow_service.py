from sqlalchemy.orm import Session
from shared.models.database import UsageLog, User
from services.api_gateway.services.llm_service import generate_completion
from datetime import datetime


async def process_workflow(
    db: Session,
    user: User,
    prompt: str,
    model: str,
    max_tokens: int,
):
    result = await generate_completion(prompt, model, max_tokens)

    usage_log = UsageLog(
        user_id=user.id,
        tenant_id=user.tenant_id,
        tokens_used=result["total_tokens"],
        operation="ai_workflow_execution",
        metadata={
            "model": model,
            "prompt_tokens": result["prompt_tokens"],
            "completion_tokens": result["completion_tokens"],
            "cost_usd": result["cost_usd"],
            "prompt_preview": prompt[:100],
        },
    )

    db.add(usage_log)
    db.commit()
    db.refresh(usage_log)

    return {
        "status": "completed",
        "ai_response": result["content"],
        "tokens_used": result["total_tokens"],
        "model_used": result["model"],
        "cost_usd": result["cost_usd"],
        "usage_log_id": usage_log.id,
        "timestamp": datetime.utcnow().isoformat(),
    }