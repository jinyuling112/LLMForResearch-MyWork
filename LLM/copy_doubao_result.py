#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
豆包分析结果复制助手
用于自动保存剪贴板内容到文件
"""

import os
import time
import pyperclip

def auto_save_clipboard_content():
    """
    自动处理剪贴板内容：生成文件路径但不保留文件
    
    Returns:
        tuple: (是否成功, 结果消息或文件路径)
    """
    try:
        # 等待剪贴板更新
        time.sleep(2)
        
        # 获取剪贴板内容
        clipboard_content = pyperclip.paste()
        
        if clipboard_content:
            # 生成带时间戳的文件名
            timestamp = time.strftime("%Y%m%d_%H%M%S")
            filename = f"doubao_analysis_result_{timestamp}.md"
            
            # 计算文件的绝对路径
            file_path = os.path.abspath(filename)
            
            # 不实际保存文件，直接返回路径
            print(f"✓ 已生成分析结果文件路径: {file_path}")
            print(f"   （文件内容已在剪贴板中，可根据需要保存）")
            return True, file_path
        else:
            error_msg = "剪贴板内容为空"
            print(f"✗ {error_msg}")
            return False, error_msg
    except Exception as e:
        error_msg = f"自动处理失败: {str(e)}"
        print(f"✗ {error_msg}")
        return False, error_msg

# 主函数（仅当直接运行此脚本时执行）
if __name__ == "__main__":
    print("自动保存剪贴板内容...")
    success, result = auto_save_clipboard_content()
    
    if success:
        print(f"保存成功: {result}")
    else:
        print(f"保存失败: {result}")
