#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试LLM模块的功能
"""

from LLM import LLM


def test_test_mode():
    """测试test模式"""
    print("=== 测试test模式 ===")
    llm = LLM(model="test_model", method="test")
    response = llm.query("请解释什么是机器学习？")
    print("回答:")
    print(response[:200] + "...")  # 只显示前200个字符
    print()


def test_web_mode():
    """测试web模式"""
    print("=== 测试web模式 ===")
    # 测试支持的web模型
    llm = LLM(model="doubao", method="web_doubao")
    response = llm.query("请解释什么是机器学习？")
    print("回答:")
    print(response)
    print()


def test_api_mode():
    """测试api模式"""
    print("=== 测试api模式 ===")
    # 测试支持的api模型
    llm = LLM(model="doubao", method="api_doubao")
    response = llm.query("请解释什么是机器学习？")
    print("回答:")
    print(response)
    print()


def test_unsupported_models():
    """测试不支持的模型"""
    print("=== 测试不支持的模型 ===")
    try:
        llm = LLM(model="unsupported", method="web_unsupported")
    except ValueError as e:
        print(f"正确捕获到异常: {e}")
    
    try:
        llm = LLM(model="unsupported", method="api_unsupported")
    except ValueError as e:
        print(f"正确捕获到异常: {e}")
    print()


def test_invalid_method():
    """测试无效的方法"""
    print("=== 测试无效的方法 ===")
    try:
        llm = LLM(model="test_model", method="invalid_method")
    except ValueError as e:
        print(f"正确捕获到异常: {e}")
    print()


if __name__ == "__main__":
    test_test_mode()
    test_web_mode()
    test_api_mode()
    test_unsupported_models()
    test_invalid_method()
    print("所有测试完成!")
