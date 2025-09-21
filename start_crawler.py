#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
网页抓取工具启动脚本
自动选择最佳版本运行
"""

import os
import sys
import subprocess

def check_admin_privileges():
    """检查是否有管理员权限"""
    try:
        import ctypes
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

def main():
    """主函数"""
    print("=" * 60)
    print("网页内容结构化抓取工具")
    print("=" * 60)
    
    # 检查是否有管理员权限
    is_admin = check_admin_privileges()
    
    if is_admin:
        print("✅ 检测到管理员权限")
        print("启动完整版本（支持自动Cookie读取）...")
        try:
            subprocess.run([sys.executable, "web_crawler_gui.py"], check=True)
        except subprocess.CalledProcessError:
            print("完整版本启动失败，尝试无需权限版本...")
            subprocess.run([sys.executable, "web_crawler_gui_no_admin.py"], check=True)
    else:
        print("⚠️ 未检测到管理员权限")
        print("启动无需权限版本（支持手动Cookie输入）...")
        try:
            subprocess.run([sys.executable, "web_crawler_gui_no_admin.py"], check=True)
        except subprocess.CalledProcessError:
            print("无需权限版本启动失败，尝试命令行版本...")
            subprocess.run([sys.executable, "web_crawler_cli.py"], check=True)

if __name__ == "__main__":
    main()




