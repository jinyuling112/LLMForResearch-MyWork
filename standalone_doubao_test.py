#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
完全独立的豆包登录测试脚本
不依赖任何LLM模块，只使用selenium
"""

import os
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

def test_doubao_login():
    """测试豆包登录功能"""
    print("开始测试豆包登录功能...")
    
    try:
        # 设置Chrome选项
        options = Options()
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-notifications')
        options.add_argument('--ignore-certificate-errors')
        options.add_argument('--start-maximized')
        
        # 启动浏览器，使用ChromeDriverManager自动管理驱动
        print("1. 启动Chrome浏览器...")
        driver = webdriver.Chrome(ChromeDriverManager().install(), options=options)
        wait = WebDriverWait(driver, 30)
        
        # 访问豆包网页
        print("2. 访问豆包网页...")
        driver.get("https://www.doubao.com/chat/")
        
        # 等待页面加载
        time.sleep(5)
        
        # 检查是否已经登录
        try:
            print("3. 检查登录状态...")
            wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "textarea[placeholder*='请输入']")))
            print("✓ 豆包已登录")
            login_success = True
        except:
            print("4. 未登录，准备登录...")
            
            # 查找登录按钮
            try:
                login_button = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button[class*='login']")))
                login_button.click()
                print("5. 点击登录按钮")
                
                # 等待登录弹窗
                wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "div[class*='login-modal']")))
                print("6. 登录弹窗已出现")
                
                # 提示用户扫码登录
                print("7. 请使用手机豆包APP扫描页面上的二维码进行登录")
                print("8. 登录成功后，脚本将自动继续...")
                
                # 等待用户登录完成
                wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "textarea[placeholder*='请输入']")))
                print("✓ 豆包登录成功")
                login_success = True
                
            except Exception as e:
                print(f"✗ 登录过程中发生错误: {str(e)}")
                login_success = False
        
        # 关闭浏览器
        driver.quit()
        
        return login_success
        
    except Exception as e:
        print(f"✗ 测试过程中发生错误: {str(e)}")
        return False

if __name__ == "__main__":
    print("豆包网页登录功能测试")
    print("=" * 50)
    success = test_doubao_login()
    print("=" * 50)
    print(f"测试结果: {'成功' if success else '失败'}")
