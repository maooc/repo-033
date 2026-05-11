from fastapi import FastAPI
from app.routers import auth, seals, applications, approvals, usage, audit

app = FastAPI(
    title="企业印章申请与用印留痕系统",
    description="MVP版本 - 实现员工用印申请、审批、用印确认和留档闭环",
    version="1.0.0"
)

app.include_router(auth.router, prefix="/api/auth", tags=["认证"])
app.include_router(seals.router, prefix="/api/seals", tags=["印章管理"])
app.include_router(applications.router, prefix="/api/applications", tags=["用印申请"])
app.include_router(approvals.router, prefix="/api/approvals", tags=["审批管理"])
app.include_router(usage.router, prefix="/api/usage", tags=["用印管理"])
app.include_router(audit.router, prefix="/api/audit", tags=["审计日志"])


@app.get("/")
def root():
    return {"message": "企业印章申请与用印留痕系统运行中", "version": "1.0.0"}


@app.get("/health")
def health():
    return {"status": "healthy", "service": "company-seal-application-audit-system"}
