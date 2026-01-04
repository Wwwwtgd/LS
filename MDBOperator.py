import pyodbc
import os
from typing import List, Dict, Any, Optional


class MDBOperator:
    def __init__(self, db_path: str):
        """
        初始化MDB操作器
        :param db_path: .mdb或.accdb文件路径
        """
        if not os.path.exists(db_path):
            raise FileNotFoundError(f"数据库文件不存在: {db_path}")

        self.conn_str = (
            r'Driver={Microsoft Access Driver (*.mdb, *.accdb)};'
            f'DBQ={os.path.abspath(db_path)};'
        )
        self.connection = None
        self.cursor = None

    def __enter__(self):
        """支持with上下文管理"""
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """退出时自动关闭连接"""
        self.close()

    def connect(self):
        """建立数据库连接"""
        try:
            self.connection = pyodbc.connect(self.conn_str)
            self.cursor = self.connection.cursor()
        except pyodbc.Error as e:
            raise ConnectionError(f"数据库连接失败: {str(e)}")

    def close(self):
        """关闭连接"""
        if self.cursor:
            self.cursor.close()
        if self.connection:
            self.connection.close()

    def execute_query(self, sql: str, params: Optional[tuple] = None) -> List[Dict[str, Any]]:
        """
        执行查询语句
        :param sql: SQL语句（使用?作为占位符）
        :param params: 参数元组
        :return: 结果列表（字典形式）
        """
        try:
            self.cursor.execute(sql, params or ())
            columns = [column[0] for column in self.cursor.description]
            return [dict(zip(columns, row)) for row in self.cursor.fetchall()]
        except pyodbc.Error as e:
            self.connection.rollback()
            raise RuntimeError(f"查询执行失败: {str(e)}")

    def execute_update(self, sql: str, params: Optional[tuple] = None) -> int:
        """
        执行增删改语句
        :param sql: SQL语句（使用?作为占位符）
        :param params: 参数元组
        :return: 影响的行数
        """
        try:
            self.cursor.execute(sql, params or ())
            self.connection.commit()
            return self.cursor.rowcount
        except pyodbc.Error as e:
            self.connection.rollback()
            raise RuntimeError(f"更新操作失败: {str(e)}")

    # -------------------- CRUD 方法 --------------------
    def select(self, table: str, columns: str = "*", where: str = None,
               params: tuple = None) -> List[Dict[str, Any]]:
        """
        查询数据
        :param table: 表名
        :param columns: 要查询的列（默认所有列）
        :param where: WHERE条件（不含WHERE关键字）
        :param params: 条件参数
        :return: 结果列表
        """
        sql = f"SELECT {columns} FROM [{table}]"
        if where:
            sql += f" WHERE {where}"
        return self.execute_query(sql, params)

    def insert(self, table: str, data: Dict[str, Any]) -> int:
        """
        插入单条数据
        :param table: 表名
        :param data: 数据字典 {列名: 值}
        :return: 影响的行数
        """
        columns = ", ".join([f"[{k}]" for k in data.keys()])
        placeholders = ", ".join(["?"] * len(data))
        sql = f"INSERT INTO [{table}] ({columns}) VALUES ({placeholders})"
        return self.execute_update(sql, tuple(data.values()))

    def update(self, table: str, data: Dict[str, Any], where: str,
               params: tuple = None) -> int:
        """
        更新数据
        :param table: 表名
        :param data: 要更新的数据 {列名: 新值}
        :param where: WHERE条件（不含WHERE关键字）
        :param params: 条件参数
        :return: 影响的行数
        """
        set_clause = ", ".join([f"[{k}] = ?" for k in data.keys()])
        sql = f"UPDATE [{table}] SET {set_clause} WHERE {where}"
        return self.execute_update(sql, tuple(data.values()) + (params or ()))

    def delete(self, table: str, where: str, params: tuple = None) -> int:
        """
        删除数据
        :param table: 表名
        :param where: WHERE条件（不含WHERE关键字）
        :param params: 条件参数
        :return: 影响的行数
        """
        sql = f"DELETE FROM [{table}] WHERE {where}"
        return self.execute_update(sql, params)

    # -------------------- 高级方法 --------------------
    def get_table_names(self) -> List[str]:
        """获取所有表名"""
        return [row.table_name for row in self.cursor.tables(tableType='TABLE')]

    def get_table_schema(self, table: str) -> List[Dict[str, str]]:
        """获取表结构信息"""
        self.cursor.execute(f"SELECT * FROM [{table}] WHERE 1=0")
        return [
            {
                "name": column[0],
                "type": column[1].__name__,
                "nullable": bool(column[6])
            }
            for column in self.cursor.description
        ]

    def insert_many(self, table: str, columns: List[str], data: List[tuple]) -> int:
        """
        批量插入数据
        :param table: 表名
        :param columns: 列名列表
        :param data: 数据列表(元组格式)
        :return: 影响的行数
        """
        if not data:
            return 0
        columns_str = ", ".join([f"[{col}]" for col in columns])
        placeholders = ", ".join(["?"] * len(columns))
        sql = f"INSERT INTO [{table}] ({columns_str}) VALUES ({placeholders})"

        try:
            self.cursor.executemany(sql, data)
            self.connection.commit()
            return len(data)
        except pyodbc.Error as e:
            self.connection.rollback()
            raise RuntimeError(f"批量插入失败: {str(e)}")

    def insert_many_dict(self, table: str, data_dict_list: List[dict]) -> int:
        """
        批量插入数据(字典列表格式)
        :param table: 表名
        :param data_dict_list: 字典列表，每个字典代表一行数据
        :return: 影响的行数
        """
        if not data_dict_list:
            return 0

        # 从第一个字典获取列名
        columns = list(data_dict_list[0].keys())
        columns_str = ", ".join([f"[{col}]" for col in columns])
        placeholders = ", ".join(["?"] * len(columns))
        sql = f"INSERT INTO [{table}] ({columns_str}) VALUES ({placeholders})"

        # 准备参数元组列表
        params_list = [tuple(item[col] for col in columns) for item in data_dict_list]

        try:
            self.cursor.executemany(sql, params_list)
            self.connection.commit()
            return len(data_dict_list)
        except pyodbc.Error as e:
            self.connection.rollback()
            raise RuntimeError(f"批量插入失败: {str(e)}")
