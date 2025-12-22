#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单的Selenium测试脚本
"""

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
import time

def main():
    print("开始测试Selenium...")
    
    options = Options()
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--disable-notifications')
    options.add_argument('--ignore-certificate-errors')
    options.add_argument('--start-maximized')
    
    try:
        # 使用webdriver-manager自动管理ChromeDriver
        from webdriver_manager.chrome import ChromeDriverManager
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=options)
        
        print("Chrome浏览器启动成功")
        
        # 访问豆包
        driver.get("https://www.doubao.com/chat/")
        print("已访问豆包网站")
        
        # 等待5秒
        time.sleep(5)
        
        # 不关闭浏览器，等待用户操作
        print("测试完成，浏览器保持打开状态")
        input("请按Enter键关闭浏览器...")
        
        driver.quit()
        print("浏览器已关闭")
        
    except Exception as e:
        print(f"测试过程中发生错误: {e}")

if __name__ == "__main__":
    main()
