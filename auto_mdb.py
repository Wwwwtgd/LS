import pandas as pd
from NewData import *
from WriteDb import *
from T_time import *


# 程序入口
if __name__ == "__main__":
    TestnovaPath = r"Testnova-SHT\\Testnova-SHT\\data\\"  # 文件位置
    book_path = "待补拉伸数据.xlsx"
    df = pd.read_excel(book_path, engine='openpyxl', sheet_name="Sheet1")  # 读取 excel 表
    testNo = 1666  # -----------------先填好"待补拉伸数据.xlsx"，再根据TestMachine-CN.mdb中最后的 testNo 加
    # 按"文件名"列分组
    # 提取除最后4个字符之外的部分（[:-4]）
    df['报告编号_分类'] = df['报告编号'].str[:-4]
    grouped = df.groupby(['力学试验日期', '类型', '报告编号_分类'], sort=False)
    for (train_day, d_type, _), group in grouped:
        filename = str(group.iloc[0]['报告编号']) + "~" + str(group.iloc[-1]['报告编号'])[-3:]
        # d_type = group.iloc[0]['类型']
        print(f"文件名：{filename}     类型：{d_type}      日期:{train_day}")
        if d_type == "钢板板材":
            d_mb = "板材拉伸.mdb"
        elif d_type == "焊评棒材" or d_type == "焊材棒材" or d_type == "钢板圆棒":
            d_mb = "圆棒拉伸.mdb"
        else:
            d_mb = "对接拉伸.mdb"
        mdb_path = new_data(TestnovaPath + d_mb, str(filename) + ".mdb")  # 创建模板
        current_time = random_time(group)  # 详细时间
        for i, (index, row) in enumerate(group.iterrows()):
            print(f"正在生成 {filename} 的第 {i} 行")
            formatted_time = current_time.strftime("%Y-%m-%d %H:%M:%S")
            write_gb_list(mdb_path, row, testNo, i, d_type, formatted_time)
            current_time += timedelta(minutes=random.randint(2, 5), seconds=random.randint(0, 59))  # 更新时间，为下一条记录做准备
            testNo = testNo + 1
        print(f"{filename} 已完成")
        current_time += timedelta(minutes=random.randint(2, 5), seconds=random.randint(0, 59))
        set_file_mtime(mdb_path, current_time)  # 设置保存时间
        print()





