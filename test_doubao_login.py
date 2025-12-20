#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
简单测试豆包登录功能
"""

import sys
import os

# 添加当前目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from LLM.web_selenium import WebSeleniumClient
    
    print("开始测试豆包登录功能...")
    print("1. 创建WebSeleniumClient实例")
    
    # 创建客户端实例
    selenium_client = WebSeleniumClient(model="doubao", headless=False)
    
    print("2. 启动浏览器")
    selenium_client.start_browser()
    
    print("3. 检查豆包登录状态")
    # 尝试登录豆包
    login_result = selenium_client.login_doubao()
    
    print(f"4. 登录结果: {'成功' if login_result else '失败'}")
    
    # 关闭浏览器
    selenium_client.close_browser()
    
    print("\n测试完成！")
    print(f"豆包登录功能: {'正常' if login_result else '存在问题'}")
    
except Exception as e:
    print(f"测试过程中发生错误: {str(e)}")
    import traceback
    traceback.print_exc()
