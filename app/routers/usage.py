from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import (
    User, Seal, SealApplication, ApplicationStatus,
    UserRole, SealUsageRecord
)
from app.schemas import (
    SealApplicationResponse,
    SealUsageRequest,
    FileUploadMetadata,
    SealUsageRecordResponse
)
from app.utils.auth import get_current_user
from app.utils.state_machine import can_use_seal
from app.utils.file_provider import mock_file_provider
from app.utils.audit_logger import log_audit, AuditActions, AuditResources
from app.routers.applications import _build_application_response

router = APIRouter()


@router.get("/pending", response_model=List[SealApplicationResponse])
async def get_pending_usage(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role not in [UserRole.SEAL_KEEPER, UserRole.ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="只有印章保管人或管理员可以查看待用印列表"
        )

    applications = db.query(SealApplication).filter(
        SealApplication.status == ApplicationStatus.APPROVED
    ).order_by(SealApplication.created_at.asc()).all()

    return [_build_application_response(app, db) for app in applications]


@router.post("/confirm", response_model=SealUsageRecordResponse)
async def confirm_usage(
    usage_data: SealUsageRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role not in [UserRole.SEAL_KEEPER, UserRole.ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="只有印章保管人或管理员可以确认用印"
        )

    application = db.query(SealApplication).filter(
        SealApplication.id == usage_data.application_id
    ).first()

    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="申请不存在"
        )

    if not can_use_seal(application.status):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"当前申请状态为 '{application.status.value}'，无法确认用印"
        )

    existing_usage = db.query(SealUsageRecord).filter(
        SealUsageRecord.application_id == usage_data.application_id
    ).first()

    if existing_usage:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该申请已确认用印"
        )

    usage_record = SealUsageRecord(
        application_id=usage_data.application_id,
        seal_keeper_id=current_user.id,
        actual_copies=usage_data.actual_copies
    )
    db.add(usage_record)

    application.status = ApplicationStatus.USED
    db.commit()
    db.refresh(usage_record)
    db.refresh(application)

    log_audit(
        db=db,
        user=current_user,
        action=AuditActions.CONFIRM_USAGE,
        resource=AuditResources.APPLICATION,
        resource_id=application.id,
        details={
            "actual_copies": usage_data.actual_copies,
            "seal_keeper_id": current_user.id
        }
    )

    seal_keeper = db.query(User).filter(User.id == current_user.id).first()
    return SealUsageRecordResponse(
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


@router.post("/upload-archive", response_model=SealUsageRecordResponse)
async def upload_archive_metadata(
    metadata: FileUploadMetadata,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role not in [UserRole.SEAL_KEEPER, UserRole.ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="只有印章保管人或管理员可以上传留档元数据"
        )

    usage_record = db.query(SealUsageRecord).filter(
        SealUsageRecord.application_id == metadata.application_id
    ).first()

    if not usage_record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用印记录不存在，请先确认用印"
        )

    if usage_record.file_hash:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该申请已上传留档元数据"
        )

    mock_file_provider.upload(
        file_name=metadata.file_name,
        file_hash=metadata.file_hash,
        file_size=metadata.file_size,
        uploaded_by=current_user.id
    )

    usage_record.file_name = metadata.file_name
    usage_record.file_hash = metadata.file_hash
    usage_record.file_size = metadata.file_size
    usage_record.uploaded_by = current_user.id

    db.commit()
    db.refresh(usage_record)

    log_audit(
        db=db,
        user=current_user,
        action=AuditActions.UPLOAD_ARCHIVE,
        resource=AuditResources.APPLICATION,
        resource_id=metadata.application_id,
        details={
            "file_name": metadata.file_name,
            "file_hash": metadata.file_hash,
            "file_size": metadata.file_size
        }
    )

    seal_keeper = db.query(User).filter(User.id == usage_record.seal_keeper_id).first()
    return SealUsageRecordResponse(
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
