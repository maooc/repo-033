import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import Session
from app.database import SessionLocal, engine
from app.models import Base, User, Seal, UserRole, SealStatus
from app.utils.auth import get_password_hash


def init_db():
    Base.metadata.create_all(bind=engine)


def seed_users(db: Session):
    users_data = [
        {
            "username": "applicant",
            "password": "applicant123",
            "real_name": "张员工",
            "role": UserRole.APPLICANT
        },
        {
            "username": "approver",
            "password": "approver123",
            "real_name": "李审批",
            "role": UserRole.APPROVER
        },
        {
            "username": "seal_keeper",
            "password": "keeper123",
            "real_name": "王保管",
            "role": UserRole.SEAL_KEEPER
        },
        {
            "username": "admin",
            "password": "admin123",
            "real_name": "赵管理",
            "role": UserRole.ADMIN
        }
    ]

    for user_data in users_data:
        existing_user = db.query(User).filter(User.username == user_data["username"]).first()
        if not existing_user:
            new_user = User(
                username=user_data["username"],
                password_hash=get_password_hash(user_data["password"]),
                real_name=user_data["real_name"],
                role=user_data["role"]
            )
            db.add(new_user)
            print(f"创建用户: {user_data['username']} ({user_data['real_name']}) - 角色: {user_data['role'].value}")

    db.commit()


def seed_seals(db: Session):
    seals_data = [
        {
            "name": "公司公章",
            "seal_type": "公章",
            "status": SealStatus.ACTIVE,
            "description": "公司法定公章，用于对外重要合同、协议等"
        },
        {
            "name": "合同专用章",
            "seal_type": "合同章",
            "status": SealStatus.ACTIVE,
            "description": "用于签订各类合同和协议"
        },
        {
            "name": "财务专用章",
            "seal_type": "财务章",
            "status": SealStatus.ACTIVE,
            "description": "用于财务相关文件和票据"
        },
        {
            "name": "法人名章",
            "seal_type": "法人章",
            "status": SealStatus.ACTIVE,
            "description": "法定代表人名章"
        },
        {
            "name": "已停用测试章",
            "seal_type": "测试章",
            "status": SealStatus.DISABLED,
            "description": "已停用的测试印章，用于测试禁用印章功能"
        }
    ]

    for seal_data in seals_data:
        existing_seal = db.query(Seal).filter(Seal.name == seal_data["name"]).first()
        if not existing_seal:
            new_seal = Seal(
                name=seal_data["name"],
                seal_type=seal_data["seal_type"],
                status=seal_data["status"],
                description=seal_data["description"]
            )
            db.add(new_seal)
            print(f"创建印章: {seal_data['name']} ({seal_data['seal_type']}) - 状态: {seal_data['status'].value}")

    db.commit()


def main():
    print("=" * 60)
    print("正在初始化数据库并插入种子数据...")
    print("=" * 60)

    init_db()
    print("\n数据库表初始化完成")

    db = SessionLocal()
    try:
        print("\n" + "-" * 60)
        print("创建测试用户:")
        print("-" * 60)
        seed_users(db)

        print("\n" + "-" * 60)
        print("创建测试印章:")
        print("-" * 60)
        seed_seals(db)

        print("\n" + "=" * 60)
        print("种子数据插入完成!")
        print("=" * 60)
        print("\n测试账号信息:")
        print("-" * 60)
        print("  1. 员工申请人:")
        print("     用户名: applicant")
        print("     密码: applicant123")
        print("     姓名: 张员工")
        print("     角色: applicant (申请人)")
        print()
        print("  2. 审批人:")
        print("     用户名: approver")
        print("     密码: approver123")
        print("     姓名: 李审批")
        print("     角色: approver (审批人)")
        print()
        print("  3. 印章保管人:")
        print("     用户名: seal_keeper")
        print("     密码: keeper123")
        print("     姓名: 王保管")
        print("     角色: seal_keeper (印章保管人)")
        print()
        print("  4. 管理员:")
        print("     用户名: admin")
        print("     密码: admin123")
        print("     姓名: 赵管理")
        print("     角色: admin (管理员)")
        print("\n" + "=" * 60)
    finally:
        db.close()


if __name__ == "__main__":
    main()
