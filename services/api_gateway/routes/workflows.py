# from fastapi import APIRouter, Depends, HTTPException
# from sqlalchemy.orm import Session
# import uuid

# from services.api_gateway.core.auth import get_current_user, get_db
# from shared.schemas.pydantic_models import WorkflowRequest, WorkflowResponse
# from shared.models.database import UsageLog

# router = APIRouter()


# @router.post("/workflows/create", response_model=WorkflowResponse)
# async def create_workflow(
#     request: WorkflowRequest,
#     user=Depends(get_current_user),
#     db: Session = Depends(get_db)
# ):
#     task_id = str(uuid.uuid4())

#     tokens_used = request.max_tokens or len(request.prompt) * 2

#     log = UsageLog(
#         user_id=user.id,
#         tenant_id=user.tenant_id,
#         tokens_used=tokens_used,
#         operation="workflow_create"
#     )

#     db.add(log)
#     db.commit()

#     return WorkflowResponse(
#         task_id=task_id,
#         status="queued",
#         tokens_used=tokens_used,
#         result={"message": f"Workflow created for prompt: {request.prompt[:50]}"}
#     )


# @router.get("/workflows/{task_id}", response_model=WorkflowResponse)
# async def get_workflow(task_id: str):
#     return WorkflowResponse(
#         task_id=task_id,
#         status="completed",
#         tokens_used=1500,
#         result={"summary": "AI workflow completed successfully"}
#     )
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from pydantic import BaseModel
from typing import Optional

from services.api_gateway.core.auth import get_current_user, get_db
from services.api_gateway.services.workflow_service import process_workflow
from shared.models.database import UsageLog

router = APIRouter()


class WorkflowRequest(BaseModel):
    prompt: str
    model: Optional[str] = "gpt-4o-mini"
    max_tokens: Optional[int] = 1000


class WorkflowResponse(BaseModel):
    status: str
    ai_response: str
    tokens_used: int
    model_used: str
    cost_usd: float
    usage_log_id: int
    timestamp: str


@router.post("/workflows/create", response_model=WorkflowResponse)
async def create_workflow(
    request: WorkflowRequest,
    user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        return await process_workflow(
            db=db,
            user=user,
            prompt=request.prompt,
            model=request.model,
            max_tokens=request.max_tokens,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/workflows/usage")
async def usage(user=Depends(get_current_user), db: Session = Depends(get_db)):
    total_logs = db.query(UsageLog).filter(
        UsageLog.user_id == user.id
    ).count()

    total_tokens = (
        db.query(func.sum(UsageLog.tokens_used))
        .filter(UsageLog.user_id == user.id)
        .scalar()
        or 0
    )

    return {
        "tenant_id": user.tenant_id,
        "total_workflows": total_logs,
        "total_tokens_used": int(total_tokens),
    }