#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
收银小工具 - 专业级桌面收银系统
适用于线下实体店（便利店/小吃店）

功能特性：
- 商品分类管理
- 员工登录与权限管理（收银员/管理员）
- 销售数据导出Excel
- 交班结算功能
- 深色/浅色主题切换

技术栈：
- Python 3
- Tkinter (GUI)
- SQLite (数据库)
- openpyxl (Excel导出，可选)
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from login_window import LoginWindow

def check_dependencies():
    missing = []
    
    try:
        import tkinter
    except ImportError:
        missing.append("tkinter")
    
    if missing:
        print("错误：缺少必要的依赖库：")
        for lib in missing:
            print(f"  - {lib}")
        print("\n请安装缺少的库后重试。")
        sys.exit(1)
    
    try:
        import openpyxl
        print("[信息] openpyxl 已安装，Excel导出功能可用")
    except ImportError:
        print("[警告] openpyxl 未安装，Excel导出功能将不可用")
        print("       如需使用Excel导出功能，请运行：pip install openpyxl")

def main():
    print("=" * 50)
    print("   收银小工具 v1.0.0")
    print("=" * 50)
    print()
    
    check_dependencies()
    
    print()
    print("正在启动应用...")
    print("默认管理员账号：admin / admin123")
    print()
    
    app = LoginWindow()
    app.run()

if __name__ == "__main__":
    main()
