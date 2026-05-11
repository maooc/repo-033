from sqlalchemy import Column, Integer, String, Text, DateTime, Enum, ForeignKey, Numeric
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.database import Base


class UserRole(str, enum.Enum):
    APPLICANT = "applicant"
    APPROVER = "approver"
    SEAL_KEEPER = "seal_keeper"
    ADMIN = "admin"


class ApplicationStatus(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    USED = "used"
    CANCELLED = "cancelled"


class SealStatus(str, enum.Enum):
    ACTIVE = "active"
    DISABLED = "disabled"


class ApprovalAction(str, enum.Enum):
    APPROVE = "approve"
    REJECT = "reject"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    real_name = Column(String(50), nullable=False)
    role = Column(Enum(UserRole), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    applications = relationship("SealApplication", back_populates="applicant", foreign_keys="SealApplication.applicant_id")
    approvals = relationship("ApprovalRecord", back_populates="approver", foreign_keys="ApprovalRecord.approver_id")
    usage_records_as_keeper = relationship("SealUsageRecord", back_populates="seal_keeper", foreign_keys="SealUsageRecord.seal_keeper_id")
    usage_records_as_uploader = relationship("SealUsageRecord", back_populates="uploader_user", foreign_keys="SealUsageRecord.uploaded_by")
    audit_logs = relationship("AuditLog", back_populates="user", foreign_keys="AuditLog.user_id")


class Seal(Base):
    __tablename__ = "seals"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    seal_type = Column(String(50), nullable=False)
    status = Column(Enum(SealStatus), default=SealStatus.ACTIVE, nullable=False)
    description = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    applications = relationship("SealApplication", back_populates="seal")


class SealApplication(Base):
    __tablename__ = "seal_applications"

    id = Column(Integer, primary_key=True, index=True)
    applicant_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    seal_id = Column(Integer, ForeignKey("seals.id"), nullable=False)
    application_reason = Column(Text, nullable=False)
    document_name = Column(String(255))
    requested_copies = Column(Integer, default=1)
    status = Column(Enum(ApplicationStatus), default=ApplicationStatus.PENDING, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    applicant = relationship("User", back_populates="applications")
    seal = relationship("Seal", back_populates="applications")
    approval_records = relationship("ApprovalRecord", back_populates="application")
    usage_record = relationship("SealUsageRecord", back_populates="application", uselist=False)


class ApprovalRecord(Base):
    __tablename__ = "approval_records"

    id = Column(Integer, primary_key=True, index=True)
    application_id = Column(Integer, ForeignKey("seal_applications.id"), nullable=False)
    approver_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    action = Column(Enum(ApprovalAction), nullable=False)
    comment = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    application = relationship("SealApplication", back_populates="approval_records")
    approver = relationship("User", back_populates="approvals")


class SealUsageRecord(Base):
    __tablename__ = "seal_usage_records"

    id = Column(Integer, primary_key=True, index=True)
    application_id = Column(Integer, ForeignKey("seal_applications.id"), nullable=False, unique=True)
    seal_keeper_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    actual_copies = Column(Integer, nullable=False)
    file_name = Column(String(255))
    file_hash = Column(String(255))
    file_size = Column(Integer)
    uploaded_by = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime, default=datetime.utcnow)

    application = relationship("SealApplication", back_populates="usage_record")
    seal_keeper = relationship("User", back_populates="usage_records_as_keeper", foreign_keys=[seal_keeper_id])
    uploader_user = relationship("User", back_populates="usage_records_as_uploader", foreign_keys=[uploaded_by])


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    action = Column(String(100), nullable=False)
    resource = Column(String(100))
    resource_id = Column(Integer)
    details = Column(Text)
    ip_address = Column(String(50))
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="audit_logs")
