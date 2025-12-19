#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
豆包自动登录检测脚本
功能：自动启动Chrome浏览器，打开豆包，检测用户登录状态
"""

import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


def main():
    """主函数"""
    print("豆包自动登录检测脚本")
    print("="*60)
    
    try:
        # 启动Chrome浏览器
        print("🚀 正在启动Chrome浏览器...")
        options = Options()
        # 基础配置选项
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-notifications")
        options.add_argument("--ignore-certificate-errors")
        options.add_argument("--start-maximized")
        
        # 尝试启动浏览器
        driver = webdriver.Chrome(options=options)
        print("✅ Chrome浏览器启动成功")
        
        # 打开豆包
        print("🌐 正在打开豆包...")
        driver.get("https://www.doubao.com/chat/")
        
        # 等待登录
        print("🔄 请扫码登录豆包...")
        
        wait = WebDriverWait(driver, 60)
        
        # 等待聊天输入框出现，检测登录状态
        wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "textarea")))
        print("✅ 豆包登录成功")
        print("� 登录检测完成，浏览器将保持打开状态")
        print("💡 提示：您可以在浏览器中继续使用豆包")
        
        # 保持浏览器打开，让用户操作
        input("\n按Enter键退出脚本...")
            
    except Exception as e:
        print(f"❌ 脚本执行出错: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        # 不自动关闭浏览器
        pass


if __name__ == "__main__":
    main()