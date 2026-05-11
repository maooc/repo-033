#!/bin/bash

echo "========================================"
echo "  启动企业印章申请与用印留痕系统"
echo "========================================"

echo ""
echo "[1/3] 等待数据库就绪..."
python -m scripts.init_db

if [ $? -ne 0 ]; then
    echo "数据库初始化失败!"
    exit 1
fi

echo ""
echo "[2/3] 启动 FastAPI 服务..."
echo ""
echo "API 文档地址:"
echo "  - Swagger UI: http://localhost:8000/docs"
echo "  - ReDoc: http://localhost:8000/redoc"
echo ""
echo "测试账号:"
echo "  - applicant / applicant123 (申请人)"
echo "  - approver / approver123 (审批人)"
echo "  - seal_keeper / keeper123 (印章保管人)"
echo "  - admin / admin123 (管理员)"
echo ""
echo "========================================"
echo ""

exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
