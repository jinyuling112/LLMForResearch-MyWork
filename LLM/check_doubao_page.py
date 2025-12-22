#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
检查豆包页面结构的脚本
"""

import os
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service

# 创建Chrome浏览器实例
options = Options()
options.add_argument('--no-sandbox')
options.add_argument('--disable-dev-shm-usage')
options.add_argument('--disable-notifications')
options.add_argument('--ignore-certificate-errors')
options.add_argument('--start-maximized')

# 使用当前目录的ChromeDriver
driver_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "chromedriver.exe")
service = Service(executable_path=driver_path)
driver = webdriver.Chrome(service=service, options=options)

try:
    # 访问豆包
    print("访问豆包网站...")
    driver.get("https://www.doubao.com/chat/")
    
    # 等待页面加载
    time.sleep(10)
    
    # 保存页面HTML
    print("保存页面HTML...")
    with open("doubao_page.html", "w", encoding="utf-8") as f:
        f.write(driver.page_source)
    
    print("页面HTML已保存到 doubao_page.html")
    print(f"当前页面标题: {driver.title}")
    print(f"当前页面URL: {driver.current_url}")
    
    # 查找所有按钮
    print("\n查找所有可见按钮...")
    buttons = driver.find_elements("tag name", "button")
    print(f"找到 {len(buttons)} 个按钮")
    
    # 打印所有可见按钮的文本和属性
    for i, button in enumerate(buttons):
        try:
            if button.is_displayed():
                button_text = button.text.strip()
                button_class = button.get_attribute("class")
                button_type = button.get_attribute("type")
                button_aria = button.get_attribute("aria-label")
                button_title = button.get_attribute("title")
                
                print(f"\n按钮 {i+1}:")
                print(f"  文本: '{button_text}'")
                print(f"  class: {button_class}")
                print(f"  type: {button_type}")
                print(f"  aria-label: {button_aria}")
                print(f"  title: {button_title}")
        except Exception as e:
            print(f"\n按钮 {i+1} 分析失败: {e}")
    
    # 查找所有输入框
    print("\n查找所有输入框...")
    inputs = driver.find_elements("tag name", "textarea")
    print(f"找到 {len(inputs)} 个textarea输入框")
    
    for i, input_box in enumerate(inputs):
        try:
            placeholder = input_box.get_attribute("placeholder")
            class_name = input_box.get_attribute("class")
            
            print(f"\n输入框 {i+1}:")
            print(f"  placeholder: '{placeholder}'")
            print(f"  class: {class_name}")
        except Exception as e:
            print(f"\n输入框 {i+1} 分析失败: {e}")
    
    input("\n按Enter键关闭浏览器...")
    
finally:
    driver.quit()