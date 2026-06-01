"""
初始化 MySQL 数据库、表结构及演示数据。

用法（在项目根目录 student_mgmt 下）:
    python scripts/init_db.py
"""

import sys
from datetime import date
from pathlib import Path

# 将项目根目录加入 path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import pymysql
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session

from app.auth import hash_password
from app.config import settings
from app.database import Base, SessionLocal, engine
from app.models import Clazz, Course, Grade, Student, User


def create_database_if_not_exists():
    conn = pymysql.connect(
        host=settings.mysql_host,
        port=settings.mysql_port,
        user=settings.mysql_user,
        password=settings.mysql_password,
        charset="utf8mb4",
    )
    try:
        with conn.cursor() as cur:
            cur.execute(
                f"CREATE DATABASE IF NOT EXISTS `{settings.mysql_database}` "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
        conn.commit()
        print(f"数据库 `{settings.mysql_database}` 已就绪")
    finally:
        conn.close()


def seed_data(db: Session):
    if db.query(User).first():
        print("数据已存在，跳过演示数据导入")
        return

    admin = User(
        username="admin",
        password_hash=hash_password("admin123"),
        role="admin",
    )
    db.add(admin)

    c1 = Clazz(name="计算机2401班", grade_year="2024", department="计算机学院")
    c2 = Clazz(name="软件2401班", grade_year="2024", department="计算机学院")
    db.add_all([c1, c2])
    db.flush()

    s1 = Student(
        student_no="2024001001",
        name="张三",
        gender="男",
        birth_date=date(2006, 3, 15),
        phone="13800000001",
        email="zhangsan@example.com",
        class_id=c1.id,
        enrolled_at=date(2024, 9, 1),
    )
    s2 = Student(
        student_no="2024001002",
        name="李四",
        gender="女",
        birth_date=date(2006, 7, 20),
        phone="13800000002",
        email="lisi@example.com",
        class_id=c2.id,
        enrolled_at=date(2024, 9, 1),
    )
    db.add_all([s1, s2])
    db.flush()

    co1 = Course(code="CS101", name="Python程序设计", credit=3.0, teacher_name="王老师")
    co2 = Course(code="MA201", name="高等数学", credit=4.0, teacher_name="李老师")
    db.add_all([co1, co2])
    db.flush()

    db.add_all(
        [
            Grade(
                student_id=s1.id,
                course_id=co1.id,
                score=92.5,
                semester="2024-2025-1",
                exam_date=date(2025, 1, 10),
            ),
            Grade(
                student_id=s1.id,
                course_id=co2.id,
                score=88.0,
                semester="2024-2025-1",
                exam_date=date(2025, 1, 12),
            ),
            Grade(
                student_id=s2.id,
                course_id=co1.id,
                score=95.0,
                semester="2024-2025-1",
                exam_date=date(2025, 1, 10),
            ),
        ]
    )
    db.commit()
    print("演示数据导入完成")
    print("  管理员账号: admin / admin123")


def main():
    print("正在连接 MySQL...")
    create_database_if_not_exists()
    print("正在创建表结构...")
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_data(db)
    finally:
        db.close()
    print("初始化完成。运行: python run.py")


if __name__ == "__main__":
    main()
