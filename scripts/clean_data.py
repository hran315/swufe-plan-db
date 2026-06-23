"""清洗原始数据。"""

from swufe_plan_db.cleaner import process_raw_data


def main():
    print("开始清洗数据...")
    process_raw_data()
    print("数据清洗完成。")


if __name__ == "__main__":
    main()
