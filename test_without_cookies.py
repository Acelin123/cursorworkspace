#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
无Cookie测试脚本
用于测试网页抓取功能，不依赖浏览器登录状态
"""

import requests
from bs4 import BeautifulSoup
import json
from pathlib import Path

def test_basic_crawling():
    """测试基本抓取功能"""
    print("测试基本网页抓取功能...")
    
    # 使用一个公开的测试网站
    test_url = "https://httpbin.org/html"
    
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }
        
        response = requests.get(test_url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # 提取标题
        title = soup.find('title')
        if title:
            print(f"✅ 页面标题: {title.get_text().strip()}")
        
        # 提取段落
        paragraphs = soup.find_all('p')
        print(f"✅ 找到 {len(paragraphs)} 个段落")
        
        # 提取链接
        links = soup.find_all('a')
        print(f"✅ 找到 {len(links)} 个链接")
        
        return True
        
    except Exception as e:
        print(f"❌ 基本抓取测试失败: {e}")
        return False

def test_douban_access():
    """测试豆瓣网站访问"""
    print("测试豆瓣网站访问...")
    
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }
        
        # 测试豆瓣首页
        response = requests.get("https://www.douban.com", headers=headers, timeout=10)
        
        if response.status_code == 200:
            print("✅ 豆瓣网站可以访问")
            return True
        else:
            print(f"⚠️ 豆瓣网站返回状态码: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ 豆瓣网站访问失败: {e}")
        return False

def create_simple_config():
    """创建简化配置"""
    print("创建简化配置...")
    
    simple_config = {
        "target_url": "https://httpbin.org/html",
        "browser_type": "chrome",
        "save_path": "./test_output",
        "exclude_selectors": []
    }
    
    try:
        with open('simple_config.json', 'w', encoding='utf-8') as f:
            json.dump(simple_config, f, indent=2, ensure_ascii=False)
        
        print("✅ 简化配置文件已创建: simple_config.json")
        return True
        
    except Exception as e:
        print(f"❌ 创建简化配置失败: {e}")
        return False

def main():
    """主函数"""
    print("=" * 60)
    print("无Cookie网页抓取测试")
    print("=" * 60)
    
    tests = [
        test_basic_crawling,
        test_douban_access,
        create_simple_config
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
    
    print("=" * 60)
    print(f"测试结果: {passed}/{total} 通过")
    
    if passed == total:
        print("✅ 基本功能测试通过！")
        print("\n建议:")
        print("1. 以管理员身份运行命令提示符")
        print("2. 在浏览器中登录豆瓣网站")
        print("3. 运行: python web_knowledge_crawler.py")
    else:
        print("❌ 部分测试失败")
        print("\n解决方案:")
        print("1. 检查网络连接")
        print("2. 以管理员身份运行")
        print("3. 确认浏览器已安装并登录")
    
    print("=" * 60)

if __name__ == "__main__":
    main()



