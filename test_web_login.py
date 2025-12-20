#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试脚本：验证豆包网页登录功能
"""

from LLM.llm_client import LLM

def test_doubao_web_login():
    """
    测试豆包网页登录功能
    """
    try:
        # 创建LLM客户端，使用豆包web模式
        llm_client = LLM(model="doubao", method="web_doubao")
        
        # 发送测试消息
        response = llm_client.query(prompt="你好，我是测试用户")
        
        # 打印结果
        print("\n" + "="*50)
        print("测试结果：")
        print(response)
        print("="*50)
        
    except Exception as e:
        print(f"测试失败: {str(e)}")

if __name__ == "__main__":
    print("开始测试豆包网页登录功能...")
    print("注意：请确保已安装Chrome浏览器和ChromeDriver")
    print("首次运行需要扫码登录豆包")
    print("="*50)
    test_doubao_web_login()
