from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime

class UserCreate(BaseModel):
    email: str
    password: str
    tenant_id: str = "default"

class User(BaseModel):
    id: int
    email: str
    tenant_id: str
    token_quota: int = 1000000

class Tenant(BaseModel):
    id: str
    name: str
    max_users: int = 100

class WorkflowRequest(BaseModel):
    prompt: str
    context: Optional[List[Dict[str, Any]]] = None
    tools: Optional[List[str]] = None
    max_tokens: int = 4096

class WorkflowResponse(BaseModel):
    task_id: str
    status: str
    result: Optional[Dict[str, Any]] = None
    tokens_used: int = 0
