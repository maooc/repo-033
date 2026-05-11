from sqlalchemy.orm import Session
from app.models import AuditLog, User
from typing import Optional
import json


def log_audit(
    db: Session,
    user: User,
    action: str,
    resource: Optional[str] = None,
    resource_id: Optional[int] = None,
    details: Optional[dict] = None,
    ip_address: Optional[str] = None
) -> AuditLog:
    audit_log = AuditLog(
        user_id=user.id,
        action=action,
        resource=resource,
        resource_id=resource_id,
        details=json.dumps(details) if details else None,
        ip_address=ip_address
    )
    db.add(audit_log)
    db.commit()
    db.refresh(audit_log)
    return audit_log


class AuditActions:
    LOGIN = "用户登录"
    CREATE_APPLICATION = "创建用印申请"
    VIEW_APPLICATION = "查看申请详情"
    APPROVE_APPLICATION = "审批通过申请"
    REJECT_APPLICATION = "审批驳回申请"
    CONFIRM_USAGE = "确认用印"
    UPLOAD_ARCHIVE = "上传留档元数据"
    VIEW_SEALS = "查看印章列表"
    DISABLE_SEAL = "禁用印章"
    ENABLE_SEAL = "启用印章"
    VIEW_AUDIT_LOGS = "查看审计日志"


class AuditResources:
    USER = "用户"
    SEAL = "印章"
    APPLICATION = "用印申请"
    AUDIT_LOG = "审计日志"
