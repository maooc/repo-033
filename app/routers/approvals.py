from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import (
    User, Seal, SealApplication, ApplicationStatus, 
    UserRole, ApprovalAction, ApprovalRecord
)
from app.schemas import SealApplicationResponse, ApprovalActionRequest
from app.utils.auth import get_current_user
from app.utils.state_machine import can_transition, get_next_status
from app.utils.audit_logger import log_audit, AuditActions, AuditResources
from app.routers.applications import _build_application_response

router = APIRouter()


@router.get("/pending", response_model=List[SealApplicationResponse])
async def get_pending_approvals(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role not in [UserRole.APPROVER, UserRole.ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="只有审批人或管理员可以查看待审批列表"
        )

    applications = db.query(SealApplication).filter(
        SealApplication.status == ApplicationStatus.PENDING
    ).order_by(SealApplication.created_at.asc()).all()

    return [_build_application_response(app, db) for app in applications]


def _process_approval(
    application_id: int,
    action: ApprovalAction,
    comment: str,
    db: Session,
    current_user: User
):
    application = db.query(SealApplication).filter(SealApplication.id == application_id).first()
    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="申请不存在"
        )

    if not can_transition(application.status, action):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"当前申请状态为 '{application.status.value}'，无法执行此操作"
        )

    approval_record = ApprovalRecord(
        application_id=application_id,
        approver_id=current_user.id,
        action=action,
        comment=comment
    )
    db.add(approval_record)

    application.status = get_next_status(application.status, action)
    db.commit()
    db.refresh(application)

    return application, approval_record


@router.post("/approve", response_model=SealApplicationResponse)
async def approve_application(
    approval_data: ApprovalActionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role not in [UserRole.APPROVER, UserRole.ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="只有审批人或管理员可以审批申请"
        )

    application, approval_record = _process_approval(
        application_id=approval_data.application_id,
        action=ApprovalAction.APPROVE,
        comment=approval_data.comment,
        db=db,
        current_user=current_user
    )

    log_audit(
        db=db,
        user=current_user,
        action=AuditActions.APPROVE_APPLICATION,
        resource=AuditResources.APPLICATION,
        resource_id=application.id,
        details={
            "comment": approval_data.comment,
            "new_status": ApplicationStatus.APPROVED.value
        }
    )

    return _build_application_response(application, db)


@router.post("/reject", response_model=SealApplicationResponse)
async def reject_application(
    approval_data: ApprovalActionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role not in [UserRole.APPROVER, UserRole.ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="只有审批人或管理员可以审批申请"
        )

    application, approval_record = _process_approval(
        application_id=approval_data.application_id,
        action=ApprovalAction.REJECT,
        comment=approval_data.comment,
        db=db,
        current_user=current_user
    )

    log_audit(
        db=db,
        user=current_user,
        action=AuditActions.REJECT_APPLICATION,
        resource=AuditResources.APPLICATION,
        resource_id=application.id,
        details={
            "comment": approval_data.comment,
            "new_status": ApplicationStatus.REJECTED.value
        }
    )

    return _build_application_response(application, db)
