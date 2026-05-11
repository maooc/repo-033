import sys
import os
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import engine, SessionLocal
from app.models import Base


def wait_for_db(max_retries=30, retry_interval=2):
    print("等待数据库连接...")
    for i in range(max_retries):
        try:
            conn = engine.connect()
            conn.close()
            print("数据库连接成功!")
            return True
        except Exception as e:
            if i < max_retries - 1:
                print(f"数据库连接失败，{retry_interval}秒后重试... ({i+1}/{max_retries})")
                time.sleep(retry_interval)
            else:
                print(f"数据库连接失败，已重试 {max_retries} 次")
                print(f"错误: {e}")
                return False
    return False


def run_migrations():
    print("\n运行数据库迁移...")
    try:
        from alembic.config import Config
        from alembic import command
        
        alembic_cfg = Config("alembic.ini")
        command.upgrade(alembic_cfg, "head")
        print("数据库迁移完成!")
        return True
    except Exception as e:
        print(f"迁移失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def run_seed():
    print("\n运行种子数据...")
    try:
        from scripts.seed_data import seed_users, seed_seals, init_db as init_tables
        
        db = SessionLocal()
        try:
            seed_users(db)
            seed_seals(db)
            print("种子数据插入完成!")
        finally:
            db.close()
        return True
    except Exception as e:
        print(f"种子数据插入失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    print("=" * 60)
    print("开始初始化数据库...")
    print("=" * 60)

    if not wait_for_db():
        sys.exit(1)

    if not run_migrations():
        print("\n尝试使用备用方式创建表...")
        try:
            Base.metadata.create_all(bind=engine)
            print("表创建成功!")
        except Exception as e:
            print(f"表创建失败: {e}")
            sys.exit(1)

    if not run_seed():
        sys.exit(1)

    print("\n" + "=" * 60)
    print("数据库初始化完成!")
    print("=" * 60)


if __name__ == "__main__":
    main()
