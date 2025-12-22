#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
调试豆包页面功能的脚本
用于诊断文件上传和复制按钮定位问题
"""

import os
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

def main():
    """
    主函数，用于调试豆包页面功能
    """
    print("=" * 60)
    print("豆包页面功能调试脚本")
    print("=" * 60)
    print()
    
    # 设置Chrome选项
    options = Options()
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--disable-notifications')
    options.add_argument('--start-maximized')
    
    # 启动Chrome浏览器
    print("启动Chrome浏览器...")
    try:
        # 使用webdriver-manager自动获取ChromeDriver
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=options)
        wait = WebDriverWait(driver, 30)
        
        # 访问豆包
        driver.get("https://www.doubao.com/chat/")
        print("已访问豆包网页")
        
        # 等待用户手动登录
        print("\n请手动登录豆包，然后按Enter键继续...")
        input()
        
        # 1. 调试文件上传功能
        print("\n" + "=" * 60)
        print("调试文件上传功能")
        print("=" * 60)
        
        try:
            # 查找文件上传输入框
            print("查找文件上传输入框...")
            
            # 尝试多种方式定位
            upload_inputs = []
            
            # 方式1: 使用data-testid
            try:
                upload_input = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "input[data-testid='upload-file-input']")))
                upload_inputs.append(('data-testid=upload-file-input', upload_input))
                print("✓ 找到: input[data-testid='upload-file-input']")
            except Exception as e:
                print(f"✗ 未找到 input[data-testid='upload-file-input']: {e}")
            
            # 方式2: 使用type='file'
            try:
                upload_inputs_all = driver.find_elements(By.CSS_SELECTOR, "input[type='file']")
                if upload_inputs_all:
                    for i, upload_input in enumerate(upload_inputs_all):
                        upload_inputs.append((f'type=file#{i}', upload_input))
                        print(f"✓ 找到: input[type='file'] #{i}")
            except Exception as e:
                print(f"✗ 未找到 input[type='file']: {e}")
            
            # 输出所有找到的上传元素
            if upload_inputs:
                print(f"\n共找到 {len(upload_inputs)} 个文件上传元素:")
                for name, upload_input in upload_inputs:
                    print(f"- {name}:")
                    print(f"  可见性: {upload_input.is_displayed()}")
                    print(f"  可交互性: {upload_input.is_enabled()}")
                    print(f"  HTML: {upload_input.get_attribute('outerHTML')}")
                    
                    # 尝试上传文件
                    test_file = r"C:\Users\jinyuling\Desktop\11.pdf"
                    if os.path.exists(test_file):
                        try:
                            print(f"  尝试上传文件: {os.path.basename(test_file)}")
                            upload_input.send_keys(test_file)
                            print(f"  ✓ 文件上传成功")
                            print(f"  检查文件名是否显示在输入框...")
                            
                            # 等待几秒钟
                            time.sleep(3)
                            
                            # 查找聊天输入框
                            try:
                                chat_input = driver.find_element(By.CSS_SELECTOR, "textarea[placeholder*='发消息']")
                                input_value = chat_input.get_attribute("value")
                                if input_value:
                                    print(f"  ✓ 输入框内容: {input_value}")
                            except Exception as e:
                                print(f"  ✗ 查找输入框失败: {e}")
                                
                        except Exception as e:
                            print(f"  ✗ 文件上传失败: {e}")
            else:
                print("\n✗ 未找到任何文件上传元素")
                
        except Exception as e:
            print(f"调试文件上传功能出错: {e}")
        
        # 2. 调试复制按钮功能
        print("\n" + "=" * 60)
        print("调试复制按钮功能")
        print("=" * 60)
        
        try:
            # 等待用户发送一条消息，以便有内容可以复制
            print("请手动在豆包中发送一条测试消息，然后按Enter键继续...")
            input()
            
            print("查找复制按钮...")
            
            # 尝试多种方式定位
            copy_buttons = []
            
            # 方式1: 使用常见的复制按钮选择器
            selectors = [
                "button[class*='copy']",
                "button[aria-label*='复制']",
                "button[title*='复制']",
                ".copy-btn",
                "button[data-testid*='copy']",
                "button[class*='semi-button'][class*='icon']",
                "button[class*='message-action-button']",
                "button[class*='action-button']"
            ]
            
            for selector in selectors:
                try:
                    buttons = driver.find_elements(By.CSS_SELECTOR, selector)
                    for i, button in enumerate(buttons):
                        if button.is_displayed():
                            copy_buttons.append((f"{selector}#{i}", button))
                            print(f"✓ 找到: {selector} #{i}")
                except Exception as e:
                    print(f"✗ 选择器 {selector} 查找失败: {e}")
            
            # 输出所有找到的复制按钮
            if copy_buttons:
                print(f"\n共找到 {len(copy_buttons)} 个可见的复制按钮:")
                for name, copy_button in copy_buttons:
                    print(f"- {name}:")
                    print(f"  可见性: {copy_button.is_displayed()}")
                    print(f"  可交互性: {copy_button.is_enabled()}")
                    print(f"  HTML: {copy_button.get_attribute('outerHTML')}")
                    print(f"  XPath: {copy_button.get_attribute('xpath') if hasattr(copy_button, 'xpath') else 'Not available'}")
                    
                    # 尝试点击复制按钮
                    try:
                        print(f"  尝试点击复制按钮...")
                        copy_button.click()
                        print(f"  ✓ 复制按钮点击成功")
                    except Exception as e:
                        print(f"  ✗ 直接点击失败: {e}")
                        
                        # 尝试JavaScript点击
                        try:
                            driver.execute_script("arguments[0].click();", copy_button)
                            print(f"  ✓ JavaScript点击成功")
                        except Exception as js_error:
                            print(f"  ✗ JavaScript点击失败: {js_error}")
            else:
                print("\n✗ 未找到任何可见的复制按钮")
                
                # 输出页面结构以便分析
                print("\n页面中所有按钮元素:")
                all_buttons = driver.find_elements(By.TAG_NAME, "button")
                print(f"共找到 {len(all_buttons)} 个按钮")
                
                # 只显示前20个按钮
                for i, button in enumerate(all_buttons[:20]):
                    try:
                        button_text = button.text.strip()
                        button_html = button.get_attribute('outerHTML')[:100] + '...'
                        print(f"- Button #{i}: '{button_text}' - {button_html}")
                    except Exception as e:
                        print(f"- Button #{i}: Error - {e}")
                
        except Exception as e:
            print(f"调试复制按钮功能出错: {e}")
        
        # 3. 调试聊天输入框
        print("\n" + "=" * 60)
        print("调试聊天输入框")
        print("=" * 60)
        
        try:
            print("查找聊天输入框...")
            
            # 尝试多种选择器
            input_selectors = [
                "textarea[placeholder*='发消息']",
                "textarea[placeholder*='输入']",
                "textarea"
            ]
            
            for selector in input_selectors:
                try:
                    input_box = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, selector)))
                    print(f"✓ 找到: {selector}")
                    print(f"  可见性: {input_box.is_displayed()}")
                    print(f"  可交互性: {input_box.is_enabled()}")
                    print(f"  HTML: {input_box.get_attribute('outerHTML')}")
                    break
                except Exception as e:
                    print(f"✗ 未找到 {selector}: {e}")
                    
        except Exception as e:
            print(f"调试聊天输入框出错: {e}")
        
        print("\n" + "=" * 60)
        print("调试完成")
        print("=" * 60)
        print("请分析以上调试信息，修复web_selenium.py中的选择器")
        print("按Enter键关闭浏览器...")
        input()
        
        # 关闭浏览器
        driver.quit()
        
    except Exception as e:
        print(f"启动浏览器失败: {e}")
        return

if __name__ == "__main__":
    main()