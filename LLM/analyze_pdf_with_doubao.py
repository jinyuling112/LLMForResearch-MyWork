#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
使用豆包分析PDF文件的主脚本
"""

import os
import sys
from web_selenium import WebSeleniumClient

def main():
    """
    主函数，协调PDF分析流程
    """
    print("=" * 60)
    print("使用豆包分析PDF文件")
    print("=" * 60)
    print()
    
    # 1. 使用用户指定的PDF文件
    pdf_path = r"C:\Users\jinyuling\Desktop\11.pdf"
    
    if os.path.exists(pdf_path):
        print(f"✓ 使用用户指定的PDF文件: {os.path.basename(pdf_path)}")
    else:
        print(f"错误: 用户指定的PDF文件不存在: {pdf_path}")
        print("请确保该文件存在并具有正确的路径")
        return
    
    print()
    print("=" * 60)
    print("开始启动Chrome浏览器并连接豆包")
    print("=" * 60)
    
    try:
        # 2. 创建WebSeleniumClient实例
        client = WebSeleniumClient(
            model="doubao",
            headless=False,  # 使用有头模式便于观察
            # 自动使用当前目录的chromedriver.exe
        )
        
        # 3. 启动浏览器
        client.start_browser()
        
        # 4. 登录豆包
        print("\n正在登录豆包...")
        if not client.login_doubao():
            print("登录失败，程序退出")
            return
        
        # 5. 发送消息并上传PDF
        print("\n正在上传PDF并请求分析...")
        client.send_message(
            message="请分析这个PDF文件，提取关键信息并生成结构化的分析报告。",
            files=[pdf_path]
        )
        
        # 6. 获取分析结果（自动处理：60秒后点击复制按钮并保存）
        print("\n正在等待豆包分析结果...")
        print("提示：豆包开始生成结果后，系统将自动等待60秒，然后点击复制按钮并保存分析结果")
        print("请勿关闭浏览器窗口，分析完成后将自动保存结果到Markdown文件")
        
        # 7. 获取回复
        response = client.get_response()
        
        # 8. 完成分析
        print("\n" + "=" * 60)
        print("豆包分析结果已自动处理")
        print("=" * 60)
        print("✓ 豆包分析结果已自动复制到剪贴板")
        print("✓ 分析结果已保存到当前目录的Markdown文件中")
        print("   文件名格式：doubao_analysis_result_YYYYMMDD_HHMMSS.md")
        
        # 显示生成的文件路径
        if hasattr(client, 'analysis_file_path') and client.analysis_file_path:
            print(f"✓ 生成文件的本地路径: {client.analysis_file_path}")
        
        print()
        print("分析完成！您可以在当前目录查看分析结果文件。")
        
    except Exception as e:
        print(f"\n分析过程中发生错误: {e}")
        import traceback
        traceback.print_exc()
    finally:
        # 用户要求不关闭浏览器，所以注释掉关闭代码
        print("\n分析完成，浏览器保持打开状态")
        print("请按Enter键关闭浏览器并退出程序...")
        input()  # 等待用户输入，防止程序立即结束
        # try:
        #     client.close_browser()
        #     print("\nChrome浏览器已关闭")
        # except:
        #     pass

if __name__ == "__main__":
    main()
