#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
使用浏览器驱动豆包，上传PDF文件并进行分析
"""

from LLM.web_selenium import WebSeleniumClient
import os

def analyze_pdf():
    """
    分析PDF文件的主函数
    """
    print("=" * 60)
    print("使用豆包分析PDF文件")
    print("=" * 60)
    
    try:
        # 1. 初始化WebSeleniumClient，启动浏览器并登录豆包
        print("\n1. 正在启动浏览器并登录豆包...")
        client = WebSeleniumClient(model="doubao", headless=False)
        client.start_browser()
        
        # 登录豆包
        print("\n正在登录豆包...")
        login_success = client.login_doubao()
        
        if not login_success:
            print("登录失败，无法继续分析PDF")
            client.close_browser()
            return
        
        # 2. 让用户输入PDF文件路径
        print("\n2. 请输入要分析的PDF文件路径：")
        print("   示例：C:\\Users\\username\\Documents\\example.pdf 或 ./example.pdf")
        print("   请确保PDF文件存在且路径正确")
        
        pdf_path = ""
        while not pdf_path:
            pdf_path = input("PDF文件路径: ").strip()
            
            if not pdf_path:
                print("错误：PDF文件路径不能为空，请重新输入")
                continue
            
            # 3. 验证PDF文件路径
            if not os.path.exists(pdf_path):
                print(f"错误：文件 '{pdf_path}' 不存在，请重新输入")
                pdf_path = ""
                continue
            
            if not pdf_path.lower().endswith('.pdf'):
                print(f"错误：文件 '{pdf_path}' 不是PDF文件，请重新输入")
                pdf_path = ""
                continue
            
            # 路径验证成功
            break
        
        print(f"\n已确认PDF文件：{os.path.basename(pdf_path)}")
        print(f"文件大小：{os.path.getsize(pdf_path) / 1024:.2f} KB")
        print(f"文件路径：{pdf_path}")
        
        # 4. 上传PDF文件并让豆包分析
        print("\n3. 正在上传PDF文件并让豆包分析...")
        
        # 使用改进后的send_message方法，直接传递PDF文件路径进行自动上传
        try:
            # 发送消息并上传文件
            print("发送分析请求并上传文件...")
            client.send_message(
                "请帮我分析这个PDF文件的内容，提取关键信息和主要观点。",
                files=[pdf_path]  # 传递PDF文件路径进行自动上传
            )
            
            # 5. 获取并显示豆包的分析结果
            print("\n4. 正在获取豆包的分析结果...")
            # get_response方法会自动点击复制按钮并保存结果到文件
            response = client.get_response()
            
            print("\n" + "=" * 60)
            print("豆包分析结果")
            print("=" * 60)
            print(response)
            print("\n" + "=" * 60)
            print("分析完成！")
            print("\n注意：豆包分析结果已自动复制并保存到文件中")
            
        except Exception as e:
            print(f"自动上传和分析时出错：{e}")
            print("注意：豆包网页版可能需要手动上传文件")
            print("请尝试手动上传文件到豆包网页，然后输入'continue'继续获取分析结果")
            
            user_input = input("手动上传完成后请输入'continue'：").strip()
            if user_input.lower() == 'continue':
                # 发送分析请求
                client.send_message("请分析我刚刚上传的PDF文件的内容，提取关键信息和主要观点。")
                
                # 获取并显示豆包的分析结果
                print("\n正在获取豆包的分析结果...")
                response = client.get_response()
                
                print("\n" + "=" * 60)
                print("豆包分析结果")
                print("=" * 60)
                print(response)
                print("\n" + "=" * 60)
        
        # 豆包分析结果已自动复制并保存到文件中（在get_response方法中完成）
        print("\n" + "=" * 60)
        print("豆包分析结果已自动处理")
        print("=" * 60)
        print("✓ 豆包分析结果已自动复制到剪贴板")
        print("✓ 分析结果已保存到当前目录的Markdown文件中")
        print("   文件名格式：doubao_analysis_result_YYYYMMDD_HHMMSS.md")
        print("\n您可以直接在剪贴板中粘贴分析结果到需要的地方")
        
        print("\n分析完成！")
        
    except Exception as e:
        print(f"程序出错：{e}")
    finally:
        # 关闭浏览器
        print("\n正在关闭浏览器...")
        client.close_browser()
        print("浏览器已关闭")

if __name__ == "__main__":
    analyze_pdf()
