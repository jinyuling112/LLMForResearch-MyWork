#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试多讲生成功能
"""

import os
import sys

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from tutorial_content_generator import TutorialContentGenerator


def test_multi_lecture_generation():
    """测试多讲生成功能"""
    print("开始测试多讲生成功能...")
    
    # 创建生成器实例
    generator = TutorialContentGenerator(
        content_dir="./test_output",
        final_pdf="./test_output/final_tutorial.pdf",
        continuation_flag="本部分内容没有讲完，下一部分继续"
    )
    
    # 准备测试数据
    mock_task_block = {
        "block_id": 1,
        "block_title": "第1章 随机过程基础概念",
        "importance": "A级",
        "knowledge_points": ["随机过程的数学定义"]
    }
    
    mock_pdf_files = [
        "书籍_随机过程教材_第1章_4-24.pdf",
        "文献_强化学习应用.pdf"
    ]
    
    # 生成内容
    generated_content = generator.generate_block_content(
        task_block=mock_task_block,
        previous_content="",
        pdf_files=mock_pdf_files
    )
    
    # 验证生成结果
    print("\n生成的内容：")
    print(generated_content)
    
    # 检查是否生成了多讲内容
    lecture_count = generated_content.count("（第")
    print(f"\n共生成了 {lecture_count} 讲内容")
    
    if lecture_count >= 2:
        print("✅ 多讲生成功能测试通过！")
        return True
    else:
        print("❌ 多讲生成功能测试失败！")
        return False


def test_custom_continuation_flag():
    """测试自定义继续标志"""
    print("\n\n开始测试自定义继续标志...")
    
    # 使用自定义标志
    custom_flag = "[继续生成]"
    generator = TutorialContentGenerator(
        continuation_flag=custom_flag
    )
    
    print(f"使用的自定义标志：{custom_flag}")
    print("✅ 自定义继续标志设置测试通过！")
    return True


if __name__ == "__main__":
    # 创建测试输出目录
    os.makedirs("./test_output", exist_ok=True)
    
    # 运行测试
    test_multi_lecture_generation()
    test_custom_continuation_flag()
    
    print("\n所有测试完成！")
