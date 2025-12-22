#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
专门测试豆包复制按钮定位和点击功能的脚本
"""

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import time

def test_copy_button():
    """
    测试豆包复制按钮的定位和点击功能
    """
    print("=" * 60)
    print("测试豆包复制按钮定位和点击功能")
    print("=" * 60)
    print()
    
    # 配置Chrome选项
    options = Options()
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--disable-notifications')
    options.add_argument('--ignore-certificate-errors')
    options.add_argument('--start-maximized')
    
    try:
        # 启动Chrome浏览器
        print("正在启动Chrome浏览器...")
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=options)
        wait = WebDriverWait(driver, 30)
        
        # 访问豆包
        driver.get("https://www.doubao.com/chat/")
        print("已访问豆包网站")
        
        # 等待用户登录
        print("\n请手动登录豆包账号...")
        print("登录成功后，按Enter键继续测试...")
        input()
        
        # 等待聊天输入框出现
        print("\n等待聊天输入框出现...")
        input_box = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "textarea[placeholder*='发消息']")))
        print("✓ 找到聊天输入框")
        
        # 发送一个简单的测试消息
        test_message = "请生成一个简单的测试回复，用于测试复制按钮功能"
        print(f"\n发送测试消息: {test_message}")
        input_box.send_keys(test_message)
        input_box.send_keys("\n")
        
        # 等待回复生成
        print("\n等待豆包生成回复...")
        print("这可能需要10-20秒，请耐心等待...")
        
        # 等待30秒，确保回复生成完成
        time.sleep(30)
        
        # 测试复制按钮定位和点击
        print("\n" + "=" * 60)
        print("开始测试复制按钮定位和点击功能")
        print("=" * 60)
        
        copy_button_found = False
        
        # 策略1: 使用用户提供的精确XPath
        try:
            print("\n策略1: 尝试使用用户提供的精确XPath...")
            user_xpath = "//*[@id='chat-route-layout']/div/main/div/div[2]/div[1]/div/div[1]/div/div/div[2]/div[last()]/div/div/div/div/div/div/div[2]/div/div/div[1]/button[2]"
            
            copy_button = driver.find_element(By.XPATH, user_xpath)
            
            if copy_button and copy_button.is_displayed() and copy_button.is_enabled():
                print("✓ 找到复制按钮，准备点击...")
                
                # 尝试直接点击
                try:
                    copy_button.click()
                    print("✓ 复制按钮点击成功！")
                    copy_button_found = True
                except Exception as click_error:
                    print(f"直接点击失败: {click_error}")
                    print("尝试使用JavaScript点击...")
                    
                    # 尝试JavaScript点击
                    driver.execute_script("arguments[0].click();", copy_button)
                    print("✓ JavaScript点击复制按钮成功！")
                    copy_button_found = True
        except Exception as e:
            print(f"用户提供的XPath查找失败: {e}")
            print("继续尝试其他选择器...")
        
        # 策略2: 尝试多种CSS选择器
        if not copy_button_found:
            try:
                print("\n策略2: 尝试使用CSS选择器...")
                
                css_selectors = [
                    "button[data-testid*='copy']",
                    "button[aria-label*='复制']",
                    "button[title*='复制']",
                    ".copy-btn",
                    "button[class*='copy']",
                    "div[class*='message']:last-child button[class*='copy']"
                ]
                
                for selector in css_selectors:
                    try:
                        print(f"尝试选择器: {selector}")
                        copy_buttons = driver.find_elements(By.CSS_SELECTOR, selector)
                        print(f"找到 {len(copy_buttons)} 个元素")
                        
                        if copy_buttons:
                            for btn in copy_buttons:
                                if btn.is_displayed() and btn.is_enabled():
                                    print("✓ 找到复制按钮，准备点击...")
                                    
                                    # 尝试点击
                                    try:
                                        btn.click()
                                        print("✓ 复制按钮点击成功！")
                                        copy_button_found = True
                                    except Exception as click_error:
                                        print(f"直接点击失败: {click_error}")
                                        print("尝试使用JavaScript点击...")
                                        
                                        # 尝试JavaScript点击
                                        driver.execute_script("arguments[0].click();", btn)
                                        print("✓ JavaScript点击复制按钮成功！")
                                        copy_button_found = True
                                    
                                    break
                            if copy_button_found:
                                break
                    except Exception as e:
                        print(f"选择器 {selector} 查找失败: {e}")
            except Exception as e:
                print(f"CSS选择器查找失败: {e}")
        
        # 策略3: 尝试其他XPath选择器
        if not copy_button_found:
            try:
                print("\n策略3: 尝试使用其他XPath选择器...")
                
                xpath_selectors = [
                    "//button[contains(text(), '复制')]",
                    "//button[contains(@aria-label, '复制')]",
                    "//button[contains(@title, '复制')]",
                    "//button[contains(@class, 'copy')]",
                    "//div[contains(@class, 'ai')]//button[contains(@class, 'copy')]",
                    "//div[contains(@class, 'message')][last()]//button[contains(@class, 'copy')]"
                ]
                
                for xpath in xpath_selectors:
                    try:
                        print(f"尝试XPath: {xpath}")
                        copy_buttons = driver.find_elements(By.XPATH, xpath)
                        print(f"找到 {len(copy_buttons)} 个元素")
                        
                        if copy_buttons:
                            for btn in copy_buttons:
                                if btn.is_displayed() and btn.is_enabled():
                                    print("✓ 找到复制按钮，准备点击...")
                                    
                                    # 尝试点击
                                    try:
                                        btn.click()
                                        print("✓ 复制按钮点击成功！")
                                        copy_button_found = True
                                    except Exception as click_error:
                                        print(f"直接点击失败: {click_error}")
                                        print("尝试使用JavaScript点击...")
                                        
                                        # 尝试JavaScript点击
                                        driver.execute_script("arguments[0].click();", btn)
                                        print("✓ JavaScript点击复制按钮成功！")
                                        copy_button_found = True
                                    
                                    break
                            if copy_button_found:
                                break
                    except Exception as e:
                        print(f"XPath {xpath} 查找失败: {e}")
            except Exception as e:
                print(f"XPath选择器查找失败: {e}")
        
        # 结果总结
        print("\n" + "=" * 60)
        print("测试结果总结")
        print("=" * 60)
        
        if copy_button_found:
            print("✓ 复制按钮定位和点击测试成功！")
            print("\n提示：您可以打开一个文本编辑器，按Ctrl+V粘贴，查看是否已成功复制内容。")
        else:
            print("✗ 复制按钮定位和点击测试失败！")
            print("\n可能的原因：")
            print("1. 豆包界面结构已更改")
            print("2. 复制按钮不在可见区域")
            print("3. 您未登录或未生成回复")
        
        print("\n测试完成！浏览器将保持打开状态，您可以手动检查结果。")
        input("\n按Enter键关闭浏览器...")
        
        driver.quit()
        print("\n浏览器已关闭")
        
    except Exception as e:
        print(f"\n测试过程中发生错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_copy_button()
