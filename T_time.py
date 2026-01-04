import time
import random
from datetime import datetime, timedelta
import os
import win32file
import win32con
import pywintypes


def random_time(group):
    base_date_str = group.iloc[0]['力学试验日期'].replace('.', '-')
    base_date = datetime.strptime(base_date_str, "%Y-%m-%d")
    random_hour = random.randint(8, 16)  # 小时8-16
    random_minute = random.randint(0, 59)
    random_second = random.randint(0, 59)
    current_time = base_date.replace(hour=random_hour, minute=random_minute, second=random_second)
    return current_time


def set_file_mtime(file_path, dt):
    try:
        # 转换为时间戳
        timestamp = time.mktime(dt.timetuple())
        # 设置文件修改时间
        os.utime(file_path, (timestamp, timestamp))  # (访问时间, 修改时间)
        creation_time = dt - timedelta(minutes=random.randint(24, 32), seconds=random.randint(0, 59))
        win_time = pywintypes.Time(creation_time.timestamp())
        handle = win32file.CreateFile(
            file_path,
            win32file.GENERIC_WRITE,
            0, None, win32con.OPEN_EXISTING,
            win32con.FILE_ATTRIBUTE_NORMAL, None
        )
        win32file.SetFileTime(handle, win_time, None, None)
        print(f"成功设置 {file_path} 的时间为{dt.strftime('%Y-%m-%d %H:%M:%S')}")
        handle.Close()
        return True
    except Exception as e:
        print(f"设置文件时间失败: {e}")
        return False
