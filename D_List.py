import random
import math


def get_bc_list(row, test_no, formatted_time, type_ls):
    d_list = {"TestNo": test_no}
    rm = int(row["抗拉强度"]) - 0.5 + random.random()
    reh = int(row["屈服强度"]) - 0.5 + random.random() + random.randint(8, 30)
    rel = int(row["屈服强度"]) - 0.5 + random.random()
    area = float(row["宽"]) * float(row["板厚/直径"])
    d_list["试验项目号"] = str(row['类型'])

    if type_ls == 'yc':
        d_list['标准号'] = "GB/T 228.1-2021"
        d_list["原始标距"] = str(round((5.56 * math.sqrt(area)) / 5) * 5)
        d_list["断后标距"] = "{:.2f}".format(int(d_list["原始标距"]) * (1 + float(row["伸长率"]) / 100))
        d_list["断后伸长率"] = "{:.2f}".format(row["伸长率"])
        d_list["断裂位置"] = ""
    elif type_ls == 'jt':
        d_list['标准号'] = "GB/T 2651-2023"
        d_list["原始标距"] = ""
        d_list["断后标距"] = ""
        d_list["断后伸长率"] = ""
        d_list["断裂位置"] = "母材"
    else:
        print("类型不对！！！！！！！！！！！！！")
        exit()
    d_list["项目控制号"] = "项目控制号：" + str(row["文件名"])
    d_list["试样宽度"] = "{:.2f}".format(row["宽"])
    d_list["试样厚度"] = "{:.2f}".format(row["板厚/直径"])
    d_list["试样面积"] = "{:.2f}".format(area)
    d_list["试样编号"] = str(row["试样编号"])
    d_list["抗拉强度"] = "{:.4f}".format(rm)
    d_list["上屈服强度"] = "{:.4f}".format(reh)
    d_list["下屈服强度"] = "{:.4f}".format(rel)
    d_list["最大力"] = "{:.4f}".format(area * rm)
    d_list["上屈服力"] = "{:.4f}".format(area * reh)
    d_list["下屈服力"] = "{:.4f}".format(area * rel)
    d_list["试验时间"] = formatted_time
    d_report = [
        d_list["试验项目号"],
        d_list["试样编号"],
        d_list["试样厚度"],
        d_list["试样宽度"],
        d_list["原始标距"],
        d_list["断后标距"],
        d_list["试样面积"],
        d_list["最大力"],
        d_list["上屈服力"],
        d_list["下屈服力"],
        d_list["上屈服强度"],
        d_list["下屈服强度"],
        d_list["抗拉强度"],
        d_list["断后伸长率"],
        d_list["断裂位置"]
    ]
    d_test_no_param = {  # TestNoParam
        "TestNo": int(test_no),
        "SaveFileName": str(row["文件名"]) + ".mdb",
        "DataDisp": str(d_list['标准号']),
    }
    d_test_no = {  # TestNo
        "TestNo": test_no,
        "PlayTime": formatted_time,
        "TestPreceptName": "金属快拉（板材方法B）",
        "SaveFileName": str(row["文件名"]) + ".mdb",
        "Area": area,
        "sampleShape": 1,
    }
    d_fact_name_0 = ['标准号：', '项目控制号：', '试验项目号', '试样编号', '试样厚度（ao）', '试样宽度（bo）', '原始标距（Lo）',
                     '断后标距（Lu）', '断裂位置']
    d_value_0 = [d_list['标准号'], d_list["项目控制号"], d_list["试验项目号"], d_list["试样编号"], d_list["试样厚度"],
                 d_list["试样宽度"], d_list["原始标距"], d_list["断后标距"], d_list["断裂位置"]]
    d_unit_0 = ["", "", "", "", "mm", "mm", "mm", "mm", ""]

    d_fact_name_1 = ['试验时间', '断后伸长率（A）', '抗拉强度（Rm）', '下屈服强度（ReL）', '上屈服强度（ReH）', '下屈服力（FeL）',
                     '上屈服力（FeH）', '最大力（Fm）', '试样面积（So）']
    d_value_1 = [d_list["试验时间"], d_list["断后伸长率"], d_list["抗拉强度"], d_list["下屈服强度"], d_list["上屈服强度"],
                 d_list["下屈服力"], d_list["上屈服力"], d_list["最大力"], d_list["试样面积"]]
    d_unit_1 = ["Min", "%", "MPa", "MPa", "MPa", "kN", "kN", "kN", "mm^2"]
    d_fact_value = {}
    for i in range(0, 9):
        d_fact_value[i] ={
            "TestNo": test_no,
            "littleNo": i,
            "Name": d_fact_name_0[i],
            "TheValue": d_value_0[i],
            "Unit": d_unit_0[i],
            "UserOrResultParam": 0
        }
        d_fact_value[i+9] = {
            "TestNo": test_no,
            "littleNo": i,
            "Name": d_fact_name_1[i],
            "TheValue": d_value_1[i],
            "Unit": d_unit_1[i],
            "UserOrResultParam": 1
        }
    d_orgin = [area * rm, area * reh, area * rel]
    return d_report, d_test_no_param, d_test_no, d_fact_value, d_orgin


def get_yb_list(row, test_no, formatted_time):
    d_list = {"TestNo": test_no}
    rm = int(row["抗拉强度"]) - 0.5 + random.random()
    reh = int(row["屈服强度"]) - 0.5 + random.random() + random.randint(8, 30)
    rel = int(row["屈服强度"]) - 0.5 + random.random()
    d_list["标准号"] = "GB/T 2652-2022"
    radius = int(row["板厚/直径"])/2
    area = math.pi * (radius ** 2)
    d_list["原始标距"] = 5 * int(row["板厚/直径"])
    d_list["断后伸长率"] = "{:.2f}".format(row["伸长率"])
    d_list["断后标距"] = "{:.2f}".format(d_list["原始标距"] * (1 + float(row["伸长率"]) / 100))
    d_list["项目控制号"] = "项目控制号：" + row["文件名"]
    d_list["试样直径"] = int(row["板厚/直径"])
    d_list["试样面积"] = "{:.2f}".format(area)
    d_list["试样编号"] = str(row["试样编号"])
    d_list["抗拉强度"] = "{:.4f}".format(rm)
    d_list["上屈服强度"] = "{:.4f}".format(reh)
    d_list["下屈服强度"] = "{:.4f}".format(rel)
    d_list["最大力"] = "{:.4f}".format(area * rm)
    d_list["上屈服力"] = "{:.4f}".format(area * reh)
    d_list["下屈服力"] = "{:.4f}".format(area * rel)
    d_list["断面收缩率"] = ""
    d_list["断后直径"] = ""
    d_list["试验时间"] = formatted_time
    d_report = [
        d_list["试样编号"],
        d_list["试样直径"],
        d_list["原始标距"],
        d_list["断后直径"],
        d_list["断后标距"],
        d_list["试样面积"],
        d_list["最大力"],
        d_list["上屈服力"],
        d_list["下屈服力"],
        d_list["上屈服强度"],
        d_list["下屈服强度"],
        d_list["抗拉强度"],
        d_list["断后伸长率"],
        d_list["断面收缩率"]
    ]
    d_test_no_param = {  # TestNoParam
        "TestNo": test_no,
        "SaveFileName": str(row["文件名"]) + ".mdb",
        "DataDisp": str(d_list['标准号']),
    }
    d_test_no = {  # TestNo
        "TestNo": test_no,
        "PlayTime": formatted_time,
        "TestPreceptName": "金属快拉（棒材方法B）",
        "SaveFileName": str(row["文件名"]) + ".mdb",
        "Area": area,
        "sampleShape": 1,
    }
    d_fact_name_0 = ['标准号：', '项目控制号：', '样品编号', '试样直径（do）', '原始标距（Lo）', '断后直径（du）', '断后标距（Lu）']
    d_value_0 = [d_list['标准号'], d_list["项目控制号"], d_list["试样编号"], d_list["试样直径"], d_list["原始标距"],
                 d_list["断后标距"], d_list["断后标距"]]
    d_unit_0 = ["", "", "", "mm", "mm", "mm", "mm"]
    d_fact_name_1 = ['试验时间', '断面收缩率（Z）', '断后伸长率（A）', '抗拉强度（Rm）', '下屈服强度（ReL）', '上屈服强度（ReH）',
                     '下屈服力（FeL）', '上屈服力（FeH）', '最大力（Fm）', '试样面积（So）']
    d_value_1 = [d_list["试验时间"], d_list["断面收缩率"], d_list["断后伸长率"], d_list["抗拉强度"], d_list["下屈服强度"],
                 d_list["上屈服强度"],d_list["下屈服力"], d_list["上屈服力"], d_list["最大力"], d_list["试样面积"]]
    d_unit_1 = ["Min", "%", "%", "MPa", "MPa", "MPa", "kN", "kN", "kN", "mm^2"]
    d_fact_value = {}
    for i in range(0, 7):
        d_fact_value[i] = {
            "TestNo": test_no,
            "littleNo": i,
            "Name": d_fact_name_0[i],
            "TheValue": d_value_0[i],
            "Unit": d_unit_0[i],
            "UserOrResultParam": 0
        }
    for i in range(0, 10):
        d_fact_value[i+7] = {
            "TestNo": test_no,
            "littleNo": i,
            "Name": d_fact_name_1[i],
            "TheValue": d_value_1[i],
            "Unit": d_unit_1[i],
            "UserOrResultParam": 1
        }
    d_orgin = [area * rm, area * reh, area * rel]
    return d_report, d_test_no_param, d_test_no, d_fact_value, d_orgin

