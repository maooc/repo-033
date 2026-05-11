from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import User, Seal, SealApplication, ApplicationStatus, SealStatus, ApprovalRecord, SealUsageRecord
from app.schemas import (
    SealApplicationCreate,
    SealApplicationResponse,
    ApplicationDetailResponse,
    ApprovalRecordResponse,
    SealUsageRecordResponse
)
from app.utils.auth import get_current_user
from app.utils.audit_logger import log_audit, AuditActions, AuditResources

router = APIRouter()


def _build_application_response(application: SealApplication, db: Session) -> SealApplicationResponse:
    applicant = db.query(User).filter(User.id == application.applicant_id).first()
    seal = db.query(Seal).filter(Seal.id == application.seal_id).first()
    
    response = SealApplicationResponse(
        id=application.id,
        applicant_id=application.applicant_id,
        seal_id=application.seal_id,
        application_reason=application.application_reason,
        document_name=application.document_name,
        requested_copies=application.requested_copies,
        status=application.status,
        created_at=application.created_at,
        updated_at=application.updated_at,
        applicant_name=applicant.real_name if applicant else None,
        seal_name=seal.name if seal else None
    )
    return response


@router.post("/", response_model=SealApplicationResponse)
async def create_application(
    application_data: SealApplicationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    seal = db.query(Seal).filter(Seal.id == application_data.seal_id).first()
    if not seal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="印章不存在"
        )
    
    if seal.status == SealStatus.DISABLED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"印章 '{seal.name}' 已禁用，无法申请使用"
        )

    new_application = SealApplication(
        applicant_id=current_user.id,
        seal_id=application_data.seal_id,
        application_reason=application_data.application_reason,
        document_name=application_data.document_name,
        requested_copies=application_data.requested_copies,
        status=ApplicationStatus.PENDING
    )
    db.add(new_application)
    db.commit()
    db.refresh(new_application)

    log_audit(
        db=db,
        user=current_user,
        action=AuditActions.CREATE_APPLICATION,
        resource=AuditResources.APPLICATION,
        resource_id=new_application.id,
        details={
            "seal_id": application_data.seal_id,
            "seal_name": seal.name,
            "application_reason": application_data.application_reason,
            "requested_copies": application_data.requested_copies
        }
    )

    return _build_application_response(new_application, db)


@router.get("/my", response_model=List[SealApplicationResponse])
async def get_my_applications(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    applications = db.query(SealApplication).filter(
        SealApplication.applicant_id == current_user.id
    ).order_by(SealApplication.created_at.desc()).all()
    
    return [_build_application_response(app, db) for app in applications]


@router.get("/{application_id}", response_model=ApplicationDetailResponse)
async def get_application_detail(
    application_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    application = db.query(SealApplication).filter(SealApplication.id == application_id).first()
    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="申请不存在"
        )

    log_audit(
        db=db,
        user=current_user,
        action=AuditActions.VIEW_APPLICATION,
        resource=AuditResources.APPLICATION,
        resource_id=application.id
    )

    approval_records = db.query(ApprovalRecord).filter(
        ApprovalRecord.application_id == application_id
    ).order_by(ApprovalRecord.created_at.asc()).all()

    approval_responses = []
    for record in approval_records:
        approver = db.query(User).filter(User.id == record.approver_id).first()
        approval_responses.append(
            ApprovalRecordResponse(
                id=record.id,
                application_id=record.application_id,
                approver_id=record.approver_id,
                action=record.action,
                comment=record.comment,
                created_at=record.created_at,
                approver_name=approver.real_name if approver else None
            )
        )

    usage_record = db.query(SealUsageRecord).filter(
        SealUsageRecord.application_id == application_id
    ).first()

    usage_response = None
    if usage_record:
        seal_keeper = db.query(User).filter(User.id == usage_record.seal_keeper_id).first()
        usage_response = SealUsageRecordResponse(
            id=usage_record.id,
            application_id=usage_record.application_id,
            seal_keeper_id=usage_record.seal_keeper_id,
            actual_copies=usage_record.actual_copies,
            file_name=usage_record.file_name,
            file_hash=usage_record.file_hash,
            file_size=usage_record.file_size,
            uploaded_by=usage_record.uploaded_by,
            created_at=usage_record.created_at,
            seal_keeper_name=seal_keeper.real_name if seal_keeper else None
        )

    base_response = _build_application_response(application, db)
    return ApplicationDetailResponse(
        **base_response.model_dump(),
        approval_records=approval_responses,
        usage_record=usage_response
    )
