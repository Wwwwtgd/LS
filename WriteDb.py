from MDBOperator import *
from D_List import *
from Original_data import *


def write_gb_list(mdb_path, row, test_no, index, d_type, formatted_time):
    if d_type == "钢板板材":
        d_report, d_tnp, d_test_no, d_fact_value, d_origin = get_bc_list(row, test_no, formatted_time, "yc")  # 获取写入内容
    elif d_type == "焊评棒材" or row['类型'] == "焊材棒材" or row['类型'] == "钢板圆棒":
        d_report, d_tnp, d_test_no, d_fact_value, d_origin = get_yb_list(row, test_no, formatted_time)  # 获取写入内容
    else:
        d_report, d_tnp, d_test_no, d_fact_value, d_origin = get_bc_list(row, test_no, formatted_time, "jt")  # 获取写入内容

    path_origin = get_origin_data(d_origin[0], d_origin[1], d_origin[2], test_no)
    df = pd.read_excel(path_origin, engine='openpyxl', sheet_name="TensileTest")
    mdb_machine_path = os.path.dirname(os.path.dirname(mdb_path)) + "\\TestMachine-CN.mdb"
    table_print = "ReportSecondBody"  # 打印数据界面
    table_bf = "ParamFactValue"  # 数据
    table_base = "TestNo"  # 基本数据-无用
    table_file_name = "TestNoParam"  # 文件导向表
    table_origin = "OriginalData"  # 原始记录

    with MDBOperator(mdb_path) as db:  # <文件>
        # 1. 原数据 ReportSecondBody 插入数据
        data_tuples = [{"Value": d_report[i], "Row": index, "Col": i}
                       for i in range(0, len(d_report))]
        affected = db.insert_many_dict(table_print, data_tuples)
        # print(f"1 ReportSecondBody 插入了 len(d_report) 条记录: TestNo 为{test_no}")

        # 2. 原数据 TestNoParam 插入数据
        affected = db.insert(table_file_name, d_tnp)
        # print(f"2 TestNoParam 插入了 {affected} 条记录:{d_tnp}")
        db.update("ReportFirst", data={f"Value": f"项目控制号：{str(row['文件名'])}"}, where="Row = ? AND COL = ?",
                  params=(1, 0))
        # 3. OriginalData
        # 在 insert_many 前执行
        origin_list_name = [
            'TestNo', 'PlayTime', 'LoadValue', 'PositionValue']
        data_tuples = [
            tuple(row[col] for col in origin_list_name)
            for _, row in df.iterrows()]
        try:
            rows_affected = db.insert_many(table_origin, origin_list_name, data_tuples)
            # print(f"成功插入 {rows_affected}/{len(df)} 行数据。")
        except Exception as e:
            print(f"批量插入失败：{str(e)}")
    with MDBOperator(mdb_machine_path) as db:  # <machine>
        # 4. 添加 Machine-TestNo 数据
        affected_rows = db.delete(table_base, where="[TestNo] = ?", params=(test_no,))
        # print(f"***** TestNo 删除了 {affected_rows} 条记录: TestNo 为{test_no}")
        affected_rows = db.delete(table_bf, where="[TestNo] = ?", params=(test_no,))
        # print(f"***** ParaFactValue 删除了 {affected_rows} 条记录: TestNo 为{test_no}")
        affected = db.insert(table_base, d_test_no)
        # print(f"4 TestNo 插入了 {affected} 条记录:{d_test_no}")
        # 5. 批量插入 ParaFactValue 数据
        if d_fact_value:
            data_list = [d_fact_value[i] for i in d_fact_value]
            affected = db.insert_many_dict(table_bf, data_list)
        # print(f"5 ParaFactValue 插入了 {len(d_fact_value)} 条记录")

