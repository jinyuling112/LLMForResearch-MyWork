#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
提示用户将豆包分析结果复制到剪贴板的辅助工具
"""

import time
import pyperclip
import os

def prompt_copy_doubao_result():
    """
    提示用户复制豆包分析结果到剪贴板
    """
    print("=" * 70)
    print("豆包PDF分析结果复制助手")
    print("=" * 70)
    
    # 等待用户完成豆包分析
    print("\n1. 请确保豆包已经完成了PDF文件的分析")
    print("2. 在豆包网页中，找到完整的分析结果")
    print("3. 点击豆包分析结果右下角的 '复制' 按钮")
    print("   （通常是一个带有剪贴板图标的按钮）")
    print("4. 等待分析结果被复制到剪贴板")
    
    input("\n完成上述操作后，请按Enter键继续...")
    
    # 检查剪贴板内容
    print("\n正在检查剪贴板内容...")
    time.sleep(1)  # 等待剪贴板内容更新
    
    clipboard_content = pyperclip.paste()
    
    if clipboard_content:
        print(f"✓ 成功获取剪贴板内容，长度: {len(clipboard_content)} 字符")
        
        # 保存到文件（可选）
        print("\n是否需要将剪贴板内容保存到文件？")
        save_option = input("输入 'y' 保存，或按Enter跳过: ").strip().lower()
        
        if save_option == 'y':
            # 生成文件名
            timestamp = time.strftime("%Y%m%d_%H%M%S")
            filename = f"doubao_analysis_result_{timestamp}.md"
            
            # 保存到当前目录
            with open(filename, "w", encoding="utf-8") as f:
                f.write(clipboard_content)
            
            print(f"✓ 剪贴板内容已保存到文件: {filename}")
            print(f"   文件路径: {os.path.abspath(filename)}")
        
        print("\n" + "=" * 70)
        print("操作完成！")
        print("你现在可以将剪贴板中的Markdown内容粘贴到需要的地方")
        print("=" * 70)
    else:
        print("✗ 剪贴板内容为空，请重新尝试复制豆包分析结果")
        print("\n可能的原因：")
        print("1. 豆包分析结果可能还未生成完成")
        print("2. 未成功点击豆包的复制按钮")
        print("3. 浏览器可能禁止了自动复制功能")
        print("\n请手动选中豆包分析结果，使用 Ctrl+C 复制，然后重新运行本脚本")

def integrate_with_analysis():
    """
    与PDF分析脚本集成的函数
    用于在豆包分析完成后自动提示用户复制结果
    """
    print("\n" + "=" * 70)
    print("豆包分析结果已生成")
    print("=" * 70)
    print("请按照以下步骤复制分析结果：")
    print("\n1. 回到豆包浏览器页面")
    print("2. 找到完整的PDF分析结果")
    print("3. 点击分析结果右下角的 '复制' 按钮")
    print("4. 分析结果将自动复制到剪贴板")
    
    input("\n完成复制后，请按Enter键继续...")
    
    # 检查剪贴板内容
    clipboard_content = pyperclip.paste()
    if clipboard_content:
        print(f"\n✓ 成功获取剪贴板内容，长度: {len(clipboard_content)} 字符")
        return clipboard_content
    else:
        print("\n✗ 剪贴板内容为空，请手动复制分析结果")
        return None

if __name__ == "__main__":
    # 检查是否安装了pyperclip
    try:
        import pyperclip
    except ImportError:
        print("错误：缺少pyperclip模块，请先安装")
        print("安装命令：pip install pyperclip")
        exit(1)
    
    prompt_copy_doubao_result()
