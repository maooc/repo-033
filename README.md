# 企业印章申请与用印留痕系统 (MVP)

基于 Python 3.12 + FastAPI + SQLAlchemy + PostgreSQL + Alembic 的企业印章管理系统 MVP 版本。

## 功能特性

- ✅ **核心闭环流程**: 员工提交用印申请 → 审批人审批 → 印章保管人确认用印 → 上传留档元数据
- ✅ **状态机管理**: 申请状态 (pending/approved/rejected/used/cancelled)
- ✅ **敏感操作审计**: 所有关键操作均记录审计日志
- ✅ **JWT 鉴权**: 基于角色的访问控制
- ✅ **印章管理**: active/disabled 两种状态，禁用印章不可申请
- ✅ **文件留档**: MockFileProvider，记录文件名、hash、大小和上传人

## 技术栈

- **后端**: Python 3.12, FastAPI 0.115.0
- **ORM**: SQLAlchemy 2.0
- **数据库**: PostgreSQL 15
- **迁移工具**: Alembic 1.13
- **鉴权**: JWT (python-jose, passlib)

## 快速启动

### Dockerfile 单容器启动

```bash
# 1. 构建镜像
docker build -t company-seal-application-audit-system .

# 2. 启动服务 (使用宿主机端口 18033)
docker run -d -p 18033:8000 --name company-seal-application-audit-system company-seal-application-audit-system

# 3. 健康检查
curl -fsS http://127.0.0.1:18033/health

# 4. 访问 API 文档
# Swagger UI: http://127.0.0.1:18033/docs
# ReDoc: http://127.0.0.1:18033/redoc
```

镜像内会自动启动 PostgreSQL、执行数据库初始化、写入种子数据，并把 `/app` 初始化为 Git 仓库。

## 测试账号

| 角色 | 用户名 | 密码 | 姓名 | 权限说明 |
|------|--------|------|------|----------|
| 申请人 | `applicant` | `applicant123` | 张员工 | 创建申请、查看自己的申请 |
| 审批人 | `approver` | `approver123` | 李审批 | 查看待审批、审批通过/驳回 |
| 印章保管人 | `seal_keeper` | `keeper123` | 王保管 | 查看待用印、确认用印、上传留档 |
| 管理员 | `admin` | `admin123` | 赵管理 | 所有权限 + 管理印章状态 + 查看审计日志 |

## API 接口

| 接口 | 方法 | 权限 | 说明 |
|------|------|------|------|
| `/health` | GET | 公开 | 健康检查 |
| `/api/auth/login` | POST | 公开 | 登录获取 Token |
| `/api/seals/` | GET | 已登录 | 印章列表 |
| `/api/applications/` | POST | 已登录 | 创建用印申请 |
| `/api/applications/my` | GET | 已登录 | 我的申请列表 |
| `/api/approvals/pending` | GET | 审批人/管理员 | 待审批列表 |
| `/api/approvals/approve` | POST | 审批人/管理员 | 审批通过 |
| `/api/approvals/reject` | POST | 审批人/管理员 | 审批驳回 |
| `/api/usage/pending` | GET | 印章保管人/管理员 | 待用印列表 |
| `/api/usage/confirm` | POST | 印章保管人/管理员 | 确认用印 |
| `/api/usage/upload-archive` | POST | 印章保管人/管理员 | 上传留档元数据 |
| `/api/applications/{id}` | GET | 已登录 | 申请详情 |
| `/api/audit/` | GET | 管理员 | 审计日志 |

## 验证步骤

```bash
# 1. 健康检查
curl -fsS http://127.0.0.1:18033/health

# 2. 登录测试
curl -X POST "http://127.0.0.1:18033/api/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=applicant&password=applicant123"

# 3. 查看印章列表
curl "http://127.0.0.1:18033/api/seals/" \
  -H "Authorization: Bearer <TOKEN>"

# 4. 验证 git status 为空
docker exec company-seal-application-audit-system git status --short
```

## 项目结构

```
033_company-seal-application-audit-system/
├── alembic/                  # 数据库迁移
│   ├── versions/
│   ├── env.py
│   └── __init__.py
├── alembic.ini
├── app/
│   ├── routers/              # API 路由
│   ├── utils/                # 工具模块
│   ├── config.py             # 配置
│   ├── database.py           # 数据库连接
│   ├── main.py               # 入口
│   ├── models.py             # 数据模型
│   └── schemas.py            # Pydantic 模型
├── scripts/
│   ├── docker-entrypoint.sh  # Docker 入口脚本
│   ├── init_db.py
│   └── seed_data.py          # 种子数据
├── .dockerignore
├── .env
├── Dockerfile
├── requirements.txt
└── README.md
```

## License

MIT License