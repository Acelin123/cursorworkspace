#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试Edge浏览器支持
"""

def test_edge_support():
    """测试Edge浏览器支持"""
    print("测试Edge浏览器支持...")
    
    try:
        import browser_cookie3
        print("✅ browser_cookie3 库已安装")
        
        # 测试Edge浏览器Cookie读取功能
        try:
            # 这里只是测试函数是否存在，不会实际读取cookies
            if hasattr(browser_cookie3, 'edge'):
                print("✅ Edge浏览器支持已添加")
                return True
            else:
                print("❌ Edge浏览器支持未找到")
                return False
        except Exception as e:
            print(f"❌ Edge浏览器测试失败: {e}")
            return False
            
    except ImportError:
        print("❌ browser_cookie3 库未安装")
        print("请运行: pip install browser-cookie3")
        return False

def test_config_edge():
    """测试Edge配置"""
    print("测试Edge配置...")
    
    try:
        import json
        with open('config.json', 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        browser_type = config.get('browser_type', '').lower()
        if browser_type in ['chrome', 'firefox', 'edge']:
            print(f"✅ 浏览器类型配置正确: {browser_type}")
            return True
        else:
            print(f"❌ 不支持的浏览器类型: {browser_type}")
            return False
            
    except Exception as e:
        print(f"❌ 配置测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("=" * 50)
    print("Edge浏览器支持测试")
    print("=" * 50)
    
    tests = [
        test_edge_support,
        test_config_edge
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
        print("✅ Edge浏览器支持测试通过！")
        print("\n现在可以使用Edge浏览器进行网页抓取：")
        print('在config.json中设置 "browser_type": "edge"')
    else:
        print("❌ 部分测试失败，请检查上述错误信息。")
    
    print("=" * 50)

if __name__ == "__main__":
    main()



