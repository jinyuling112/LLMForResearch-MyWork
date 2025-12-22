#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DOM结构分析脚本
用于详细分析豆包页面的DOM结构
"""

import os
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def debug_dom_structure():
    """
    详细分析DOM结构
    """
    try:
        print("启动Chrome浏览器...")
        
        # 设置Chrome选项
        options = Options()
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-notifications')
        options.add_argument('--start-maximized')
        
        # 检查本地ChromeDriver
        current_dir = os.path.dirname(os.path.abspath(__file__))
        chrome_driver_path = os.path.join(current_dir, "chromedriver.exe")
        
        if not os.path.exists(chrome_driver_path):
            print(f"未找到ChromeDriver: {chrome_driver_path}")
            return
        
        # 启动浏览器
        service = Service(executable_path=chrome_driver_path)
        driver = webdriver.Chrome(service=service, options=options)
        wait = WebDriverWait(driver, 10)
        
        # 访问豆包
        print("访问豆包网站...")
        driver.get("https://www.doubao.com/chat/")
        
        # 等待页面加载
        wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
        time.sleep(3)
        
        # 1. 详细分析聊天输入框的DOM结构
        print("\n" + "="*50)
        print("聊天输入框DOM结构分析")
        print("="*50)
        
        try:
            input_box = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "textarea[placeholder*='发消息']")))
            print("找到聊天输入框")
            
            # 输出输入框的所有属性
            print("\n输入框属性:")
            for attr in ['id', 'class', 'name', 'placeholder', 'aria-label', 'style']:
                value = input_box.get_attribute(attr)
                print(f"  {attr}: {value}")
            
            # 获取输入框的完整HTML
            print("\n输入框完整HTML:")
            print(input_box.get_attribute('outerHTML'))
            
            # 分析输入框的父元素链
            print("\n输入框父元素链:")
            parent = input_box.find_element(By.XPATH, "..")
            for level in range(5):  # 向上遍历5层父元素
                if not parent:
                    break
                
                parent_class = parent.get_attribute('class')
                parent_tag = parent.tag_name
                print(f"  第{level+1}层父元素 ({parent_tag}): {parent_class}")
                
                # 查找该父元素下的所有按钮和input元素
                if level == 0:  # 仅查看直接父元素
                    buttons = parent.find_elements(By.TAG_NAME, "button")
                    inputs = parent.find_elements(By.TAG_NAME, "input")
                    print(f"    直接父元素下的按钮数量: {len(buttons)}")
                    print(f"    直接父元素下的input数量: {len(inputs)}")
                
                try:
                    parent = parent.find_element(By.XPATH, "..")
                except:
                    break
            
        except Exception as e:
            print(f"分析聊天输入框失败: {e}")
        
        # 2. 查找所有可能的功能按钮
        print("\n" + "="*50)
        print("查找所有功能按钮")
        print("="*50)
        
        try:
            # 查找所有可见按钮
            all_buttons = driver.find_elements(By.TAG_NAME, "button")
            visible_buttons = [btn for btn in all_buttons if btn.is_displayed()]
            print(f"找到 {len(visible_buttons)} 个可见按钮")
            
            # 输出前20个按钮的信息
            for i, button in enumerate(visible_buttons[:20]):
                try:
                    button_text = button.text.strip()
                    button_class = button.get_attribute('class')
                    button_type = button.get_attribute('type')
                    aria_label = button.get_attribute('aria-label')
                    
                    print(f"\n按钮 {i+1}:")
                    print(f"  文本: '{button_text}'")
                    print(f"  class: {button_class[:100]}...")  # 只显示前100个字符
                    print(f"  type: {button_type}")
                    print(f"  aria-label: {aria_label}")
                    
                except Exception as e:
                    print(f"获取按钮 {i+1} 信息失败: {e}")
        except Exception as e:
            print(f"查找按钮失败: {e}")
        
        # 3. 查找所有隐藏元素
        print("\n" + "="*50)
        print("查找隐藏元素")
        print("="*50)
        
        try:
            # 查找所有input元素（包括隐藏的）
            all_inputs = driver.find_elements(By.TAG_NAME, "input")
            print(f"找到 {len(all_inputs)} 个input元素")
            
            for i, input_elem in enumerate(all_inputs):
                try:
                    input_type = input_elem.get_attribute('type')
                    input_class = input_elem.get_attribute('class')
                    input_id = input_elem.get_attribute('id')
                    is_visible = input_elem.is_displayed()
                    
                    print(f"\nInput {i+1}:")
                    print(f"  type: {input_type}")
                    print(f"  class: {input_class}")
                    print(f"  id: {input_id}")
                    print(f"  可见性: {is_visible}")
                    
                    if input_type == 'file':
                        # 获取隐藏的文件上传input的完整信息
                        print(f"  完整HTML: {input_elem.get_attribute('outerHTML')}")
                        
                        # 尝试直接向其发送文件路径
                        test_file = os.path.join(current_dir, "test_pdf.pdf")
                        if os.path.exists(test_file):
                            print(f"  测试文件: {test_file}")
                            print("  尝试直接向隐藏input发送文件路径...")
                            input_elem.send_keys(test_file)
                            print("  发送成功！检查页面是否显示文件上传")
                except Exception as e:
                    print(f"获取input {i+1} 信息失败: {e}")
        except Exception as e:
            print(f"查找input元素失败: {e}")
        
        # 4. 等待用户交互
        print("\n" + "="*50)
        print("请手动检查浏览器")
        print("="*50)
        print("按Enter键关闭浏览器...")
        input()
        
        # 关闭浏览器
        driver.quit()
        print("浏览器已关闭")
        
    except Exception as e:
        print(f"调试过程中出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_dom_structure()
