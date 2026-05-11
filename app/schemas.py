from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.models import UserRole, ApplicationStatus, SealStatus, ApprovalAction


class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    user_id: Optional[int] = None
    username: Optional[str] = None
    role: Optional[UserRole] = None


class UserBase(BaseModel):
    username: str
    real_name: str
    role: UserRole


class UserCreate(UserBase):
    password: str


class UserResponse(UserBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class SealBase(BaseModel):
    name: str
    seal_type: str
    description: Optional[str] = None


class SealCreate(SealBase):
    pass


class SealUpdateStatus(BaseModel):
    status: SealStatus


class SealResponse(SealBase):
    id: int
    status: SealStatus
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class SealApplicationCreate(BaseModel):
    seal_id: int
    application_reason: str
    document_name: Optional[str] = None
    requested_copies: int = 1


class SealApplicationResponse(BaseModel):
    id: int
    applicant_id: int
    seal_id: int
    application_reason: str
    document_name: Optional[str]
    requested_copies: int
    status: ApplicationStatus
    created_at: datetime
    updated_at: datetime
    applicant_name: Optional[str] = None
    seal_name: Optional[str] = None

    class Config:
        from_attributes = True


class ApprovalRecordResponse(BaseModel):
    id: int
    application_id: int
    approver_id: int
    action: ApprovalAction
    comment: Optional[str]
    created_at: datetime
    approver_name: Optional[str] = None

    class Config:
        from_attributes = True


class SealUsageRecordResponse(BaseModel):
    id: int
    application_id: int
    seal_keeper_id: int
    actual_copies: int
    file_name: Optional[str]
    file_hash: Optional[str]
    file_size: Optional[int]
    uploaded_by: Optional[int]
    created_at: datetime
    seal_keeper_name: Optional[str] = None

    class Config:
        from_attributes = True


class ApplicationDetailResponse(SealApplicationResponse):
    approval_records: list[ApprovalRecordResponse] = []
    usage_record: Optional[SealUsageRecordResponse] = None


class ApprovalActionRequest(BaseModel):
    application_id: int
    comment: Optional[str] = None


class SealUsageRequest(BaseModel):
    application_id: int
    actual_copies: int


class FileUploadMetadata(BaseModel):
    application_id: int
    file_name: str
    file_hash: str
    file_size: int


class AuditLogResponse(BaseModel):
    id: int
    user_id: Optional[int]
    action: str
    resource: Optional[str]
    resource_id: Optional[int]
    details: Optional[str]
    ip_address: Optional[str]
    created_at: datetime
    user_name: Optional[str] = None

    class Config:
        from_attributes = True
