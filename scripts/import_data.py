"""导入处理后的数据到数据库。"""

from swufe_plan_db.importer import import_all


def main():
    print("正在导入数据...")
    import_all()
    print("数据导入完成。")


if __name__ == "__main__":
    main()
