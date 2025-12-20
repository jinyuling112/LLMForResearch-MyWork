#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试自动驱动浏览器功能
"""

from LLM import LLM

def test_web_selenium():
    """
    测试Web Selenium自动驱动浏览器功能
    """
    print("测试Web Selenium自动驱动浏览器功能")
    print("=" * 50)
    
    # 创建LLM实例，使用web_doubao模式
    llm = LLM(model="doubao", method="web_doubao")
    
    # 测试提示语
    test_prompt = "你好，我是测试用户，请问你是谁？"
    
    try:
        # 调用LLM查询
        response = llm.query(prompt=test_prompt)
        
        # 打印结果
        print("\n测试结果：")
        print("=" * 50)
        print(f"提示语：{test_prompt}")
        print(f"\n回复：{response}")
        print("\n测试成功！")
    except Exception as e:
        print(f"\n测试失败：{e}")

if __name__ == "__main__":
    test_web_selenium()
