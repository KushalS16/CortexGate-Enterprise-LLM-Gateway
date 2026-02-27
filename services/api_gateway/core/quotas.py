from sqlalchemy.orm import Session
from sqlalchemy import func
from shared.models.database import UsageLog, User, settings
from datetime import datetime

def check_token_quota(db: Session, user_id: int, tokens_needed: int) -> bool:
    month_start = datetime.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    
    monthly_usage = db.query(
        func.sum(UsageLog.tokens_used)
    ).filter(
        UsageLog.user_id == user_id,
        UsageLog.created_at >= month_start
    ).scalar() or 0
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return False
    
    remaining = user.token_quota - monthly_usage
    return tokens_needed <= remaining
