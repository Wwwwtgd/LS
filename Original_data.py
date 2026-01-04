import numpy as np
import pandas as pd
import random
from math import log


def generate_curve(point_1, point_2, yield_up, yield_down):
    n = point_2 - point_1  # 总点数
    y_list = [0.0] * n  # 初始化Y值列表
    max_limit = yield_up * 0.995  # 最大值限制为yield_up的80%
    min_limit = yield_down * 1.005
    # 设置第一个点
    y_list[0] = max(yield_up, max_limit)
    if n > 1:
        # 2. 第一个点突然大幅度下降 (第2个点)
        y_list[1] = yield_up + (yield_down - yield_up) * random.uniform(1.14, 1.16)
        # 3. 中间点的小幅波动 (第3到n-1个点)
        current_y = y_list[1]
        for i in range(2, n - 1):
            change_value = abs(yield_down - yield_up) * random.uniform(0.05, 0.08)
            if random.choice([True, False]):
                current_y += change_value
                if current_y > max_limit:
                    current_y -= change_value * 2
            else:
                current_y -= change_value
                if current_y < min_limit:
                    current_y += change_value * 2
            y_list[i] = current_y
        y_list[-1] = yield_down
    return y_list


def get_origin_data(max_strength, yield_up, yield_down, test_no):
    point_nums = 3585  # 点数量
    df = pd.read_excel("888.xlsx", engine='openpyxl', sheet_name="Sheet1")
    df.iloc[:, 0] = test_no  # 第一列改为 test_no
    point_1 = int(random.uniform(0.1921, 0.2275) * point_nums)
    point_2 = int(point_1 * random.uniform(0.22524, 0.2416)) + point_1

    time_base = random.uniform(118, 168) / point_nums
    wy_base = random.uniform(20, 34) / point_nums
    for i in range(0, point_nums):
        df.iloc[i, 1] = time_base * i
        df.iloc[i, 3] = wy_base * i

    for i in range(0, point_1):
        df.iloc[i, 2] = yield_up * ((i / (point_1 - 1)) ** random.uniform(1.3, 1.45)) * random.uniform(0.996, 1.004)
    y = generate_curve(point_1, point_2, yield_up, yield_down)
    for i in range(point_1, point_2):
        df.iloc[i, 2] = y[i - point_1]

    end_rand = random.uniform(0.55, 0.69)
    i_mid = (point_2 + point_nums) / random.uniform(2.04, 2.26)  # 最高点对应的i值
    a1_i_2 = (max_strength - yield_down) / ((point_2 - i_mid) ** 2)  # 上升段系数
    a1_i_3 = (max_strength - yield_down) / ((point_2 - i_mid) ** 3)  # 上升段系数
    a2_i = (end_rand * max_strength - max_strength) / ((point_nums - i_mid) ** 2)  # 下降段系数
    for i in range(point_2, int(i_mid) + 1):
        df.iloc[i, 2] = ((max_strength - a1_i_2 * (i - i_mid) ** 2) * random.uniform(0.996, 1.004) +
                         (max_strength - a1_i_3 * (i - i_mid) ** 3) * random.uniform(0.996, 1.004)) / 2
    for i in range(int(i_mid) + 1, point_nums - 1):
        df.iloc[i, 2] = (a2_i * (i - i_mid) ** 2 + max_strength) * random.uniform(0.996, 1.004)

    df.iloc[point_nums - 1, 2] = (end_rand - random.uniform(0.04, 0.07)) * max_strength

    # rand_time_posit = random.uniform(0.56, 0.61)
    # df.iloc[:, 1] = pd.to_numeric(df.iloc[:, 1], errors="coerce") * rand_time_posit    # 第二列 --时间 PlayTime
    # df.iloc[:, 3] = pd.to_numeric(df.iloc[:, 1], errors="coerce") * rand_time_posit    # 第四列 --位移 PositionValue --X轴
    # 第三列  --载荷力
    # df.iloc[:, 2] = pd.to_numeric(df.iloc[:, 2], errors="coerce")     # 确保第三列是数值类型
    # df.iloc[:711, 2] = df.iloc[:711, 2] / 31266.47 * yield_up    # 前711行（索引0~710）
    # df.iloc[711:732, 2] = df.iloc[711:732, 2] / 30316.02 * yield_down    # 712~732行（索引711~731）
    # df.iloc[732:, 2] = df.iloc[732:, 2] / 39778.35 * max_strength    # 733行及以后（索引732及之后）
    # df.iloc[:, 2] = df.iloc[:, 2] / 39778.35 * max_strength    # 733行及以后（索引732及之后）
    output_path = r"excel//" + str(test_no) + ".xlsx"    # 写入Excel文件
    df.to_excel(output_path, index=False, sheet_name="TensileTest")
    # print(f"数据已保存至 {output_path}")
    return output_path

