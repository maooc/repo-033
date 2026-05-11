from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import User, Seal, SealStatus, UserRole
from app.schemas import SealResponse
from app.utils.auth import get_current_user
from app.utils.audit_logger import log_audit, AuditActions, AuditResources

router = APIRouter()


@router.get("/", response_model=List[SealResponse])
async def get_seals(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    log_audit(
        db=db,
        user=current_user,
        action=AuditActions.VIEW_SEALS,
        resource=AuditResources.SEAL
    )

    seals = db.query(Seal).all()
    return seals


@router.put("/{seal_id}/status", response_model=SealResponse)
async def update_seal_status(
    seal_id: int,
    status_data: dict,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="只有管理员可以修改印章状态"
        )

    seal = db.query(Seal).filter(Seal.id == seal_id).first()
    if not seal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="印章不存在"
        )

    new_status = status_data.get("status")
    if new_status not in [SealStatus.ACTIVE.value, SealStatus.DISABLED.value]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="无效的印章状态"
        )

    seal.status = SealStatus(new_status)
    db.commit()
    db.refresh(seal)

    action = AuditActions.DISABLE_SEAL if new_status == SealStatus.DISABLED.value else AuditActions.ENABLE_SEAL
    log_audit(
        db=db,
        user=current_user,
        action=action,
        resource=AuditResources.SEAL,
        resource_id=seal.id,
        details={"seal_name": seal.name, "new_status": new_status}
    )

    return seal
