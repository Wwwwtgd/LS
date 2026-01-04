import shutil
import os


def new_data(source_path, new_file):
    # 检查文件是否存在
    if not os.path.exists(source_path):
        print(f"错误：文件 '{source_path}' 不存在！")
    else:
        # 获取目录和文件名
        dir_name = os.path.dirname(source_path)
        dest_path = os.path.join(dir_name, new_file)

        try:
            # 复制文件
            shutil.copy2(str(source_path), str(dest_path))
        except Exception as e:
            print(f"复制失败：{e}")
        return dest_path
    exit()

    