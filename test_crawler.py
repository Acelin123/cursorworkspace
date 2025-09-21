#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
网页抓取工具测试脚本
用于验证工具的基本功能
"""

import json
import os
from pathlib import Path

def test_config_loading():
    """测试配置文件加载"""
    print("测试配置文件加载...")
    
    if not os.path.exists('config.json'):
        print("❌ 配置文件不存在")
        return False
    
    try:
        with open('config.json', 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        required_keys = ['target_url', 'browser_type', 'save_path']
        for key in required_keys:
            if key not in config:
                print(f"❌ 配置文件缺少必要字段: {key}")
                return False
        
        print("✅ 配置文件格式正确")
        return True
        
    except json.JSONDecodeError as e:
        print(f"❌ 配置文件JSON格式错误: {e}")
        return False
    except Exception as e:
        print(f"❌ 配置文件加载失败: {e}")
        return False

def test_dependencies():
    """测试依赖库导入"""
    print("测试依赖库导入...")
    
    required_modules = [
        'browser_cookie3',
        'requests',
        'bs4',
        'pandas',
        'PIL',
        'markdown'
    ]
    
    missing_modules = []
    for module in required_modules:
        try:
            __import__(module)
            print(f"✅ {module}")
        except ImportError:
            print(f"❌ {module}")
            missing_modules.append(module)
    
    if missing_modules:
        print(f"\n缺少以下依赖库: {', '.join(missing_modules)}")
        print("请运行: pip install -r requirements.txt")
        return False
    
    print("✅ 所有依赖库导入成功")
    return True

def test_file_structure():
    """测试文件结构"""
    print("测试文件结构...")
    
    required_files = [
        'web_knowledge_crawler.py',
        'config.json',
        'requirements.txt',
        'README.md'
    ]
    
    missing_files = []
    for file in required_files:
        if os.path.exists(file):
            print(f"✅ {file}")
        else:
            print(f"❌ {file}")
            missing_files.append(file)
    
    if missing_files:
        print(f"\n缺少以下文件: {', '.join(missing_files)}")
        return False
    
    print("✅ 文件结构完整")
    return True

def test_save_directory():
    """测试保存目录创建"""
    print("测试保存目录创建...")
    
    try:
        with open('config.json', 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        save_path = Path(config['save_path'])
        save_path.mkdir(parents=True, exist_ok=True)
        
        if save_path.exists():
            print(f"✅ 保存目录创建成功: {save_path}")
            return True
        else:
            print(f"❌ 保存目录创建失败: {save_path}")
            return False
            
    except Exception as e:
        print(f"❌ 保存目录测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("=" * 50)
    print("网页抓取工具测试")
    print("=" * 50)
    
    tests = [
        test_file_structure,
        test_config_loading,
        test_dependencies,
        test_save_directory
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test():
                passed += 1
            print()
        except Exception as e:
            print(f"❌ 测试失败: {e}")
            print()
    
    print("=" * 50)
    print(f"测试结果: {passed}/{total} 通过")
    
    if passed == total:
        print("✅ 所有测试通过！工具可以正常使用。")
        print("\n下一步:")
        print("1. 在浏览器中登录目标网站")
        print("2. 修改 config.json 中的 target_url")
        print("3. 运行: python web_knowledge_crawler.py")
    else:
        print("❌ 部分测试失败，请检查上述错误信息。")
    
    print("=" * 50)

if __name__ == "__main__":
    main()




