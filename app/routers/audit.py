from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import User, AuditLog, UserRole
from app.schemas import AuditLogResponse
from app.utils.auth import get_current_user
from app.utils.audit_logger import log_audit, AuditActions, AuditResources
import json

router = APIRouter()


@router.get("/", response_model=List[AuditLogResponse])
async def get_audit_logs(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="只有管理员可以查看审计日志"
        )

    logs = db.query(AuditLog).order_by(AuditLog.created_at.desc()).all()

    log_audit(
        db=db,
        user=current_user,
        action=AuditActions.VIEW_AUDIT_LOGS,
        resource=AuditResources.AUDIT_LOG
    )

    responses = []
    for log in logs:
        user = db.query(User).filter(User.id == log.user_id).first() if log.user_id else None
        responses.append(
            AuditLogResponse(
                id=log.id,
                user_id=log.user_id,
                action=log.action,
                resource=log.resource,
                resource_id=log.resource_id,
                details=log.details,
                ip_address=log.ip_address,
                created_at=log.created_at,
                user_name=user.real_name if user else None
            )
        )

    return responses
