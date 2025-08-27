# -*- coding: utf-8 -*-

"""
角色卡本地化工具
build.py - 使用 PyInstaller 的自动化打包脚本
"""

import os
import shutil
import subprocess
import sys

# --- 配置 ---
APP_NAME = "角色卡本地化工具"
MAIN_SCRIPT = "main.py"
ICON_FILE = "ico.ico"
OUTPUT_DIR = "dist"
BUILD_DIR = "build"

# 需要包含到打包中的额外文件或目录
# 格式: (源路径, 在包内的目标路径)
# 例如: ('data/images', 'images')
DATA_FILES = [
    ("ico.ico", "."),
    ("dark.qss", "."),
]

# PyInstaller 可能无法自动找到的隐藏导入
HIDDEN_IMPORTS = [
    "pywinstyles",
    "utils", # 确保我们的辅助模块被包含
]


def clean():
    """清理旧的打包文件和目录"""
    print("--- 正在清理旧文件 ---")
    for path in [BUILD_DIR, OUTPUT_DIR, f"{APP_NAME}.spec"]:
        if os.path.exists(path):
            try:
                if os.path.isdir(path):
                    shutil.rmtree(path)
                    print(f"已删除目录: {path}")
                else:
                    os.remove(path)
                    print(f"已删除文件: {path}")
            except OSError as e:
                print(f"清理 {path} 时出错: {e}", file=sys.stderr)
                sys.exit(1)
    print("--- 清理完成 ---\n")


def build():
    """执行 PyInstaller 打包"""
    clean()

    pyinstaller_command = [
        "uv",
        "run",
        "pyinstaller",
        "--noconfirm",  # 不提示，直接覆盖
        "--onedir",  # 打包成一个文件夹
        "--windowed",  # 无控制台窗口
        f"--name={APP_NAME}",  # 设置应用名称
        f"--icon={ICON_FILE}",  # 设置图标
    ]

    # 添加数据文件
    for src, dst in DATA_FILES:
        pyinstaller_command.append(f"--add-data={src}{os.pathsep}{dst}")

    # 添加隐藏导入
    for lib in HIDDEN_IMPORTS:
        pyinstaller_command.append(f"--hidden-import={lib}")

    # 添加主脚本
    pyinstaller_command.append(MAIN_SCRIPT)

    print("--- 开始打包 ---")
    print(f"执行命令: {' '.join(pyinstaller_command)}")

    try:
        # 使用 subprocess.run 来执行命令，并实时打印输出
        # 在 Windows 上，子进程的输出编码可能不是 'utf-8'，而是系统的默认编码（如 'gbk'）
        # 设置 encoding=None 让其使用默认编码，并设置 errors='ignore' 来忽略解码错误
        process = subprocess.Popen(
            pyinstaller_command,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding=None, # 使用系统默认编码
            errors='ignore' # 忽略无法解码的字符
        )

        # 实时读取并打印输出
        for line in iter(process.stdout.readline, ''):
            print(line.strip())
        
        process.wait() # 等待子进程结束

        if process.returncode != 0:
            print(f"\n!!! 打包失败，返回代码: {process.returncode} !!!", file=sys.stderr)
            sys.exit(1)
        
        print("\n--- 打包成功 ---")
        print(f"可执行文件位于: {os.path.abspath(OUTPUT_DIR)}")

    except FileNotFoundError:
        print("\n错误: 'uv' 命令未找到。", file=sys.stderr)
        print("请确保你已经安装了 uv 并且它在系统的 PATH 环境变量中。", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"\n打包过程中发生未知错误: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    build()