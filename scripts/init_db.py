"""初始化数据库。"""

from swufe_plan_db.database import init_database


def main():
    print("正在初始化数据库...")
    init_database()
    print("数据库初始化完成。")


if __name__ == "__main__":
    main()
