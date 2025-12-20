#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Web Selenium客户端类，用于控制Chrome浏览器与网页版LLM交互
支持豆包等网页版模型
"""

import os
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from typing import Optional, List
import time
import chromedriver_autoinstaller

class WebSeleniumClient:
    """
    Web Selenium客户端类，用于控制Chrome浏览器与网页版LLM交互
    """
    
    def __init__(self, model: str, headless: bool = False, chrome_path: Optional[str] = None, driver_path: Optional[str] = None):
        """
        初始化Web Selenium客户端
        
        Args:
            model: 模型名称，如"doubao"
            headless: 是否无头模式运行浏览器
            chrome_path: Chrome浏览器可执行文件路径
            driver_path: ChromeDriver可执行文件路径
        """
        self.model = model
        self.headless = headless
        self.chrome_path = chrome_path
        self.driver_path = driver_path
        self.driver = None
        self.wait = None
        
        # 根据模型设置URL
        self.urls = {
            "doubao": "https://www.doubao.com/chat/"
        }
        
        if model not in self.urls:
            raise ValueError(f"不支持的模型: {model}，支持的模型: {list(self.urls.keys())}")
        
        self.url = self.urls[model]
        
    def start_browser(self) -> None:
        """
        启动Chrome浏览器
        使用chromedriver_autoinstaller自动下载和安装ChromeDriver
        """
        options = Options()
        
        # 设置浏览器路径（如果提供）
        if self.chrome_path:
            options.binary_location = self.chrome_path
        
        # 设置无头模式
        if self.headless:
            options.add_argument('--headless')
            options.add_argument('--disable-gpu')
            options.add_argument('--window-size=1920,1080')
        
        # 添加其他选项
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-notifications')
        options.add_argument('--ignore-certificate-errors')
        
        # 添加解决Chrome崩溃的选项
        options.add_argument('--disable-gpu')
        options.add_argument('--window-size=1920x1080')
        options.add_argument('--start-maximized')
        options.add_argument('--disable-software-rasterizer')
        options.add_argument('--remote-debugging-port=9222')
        options.add_argument('--disable-extensions')
        options.add_argument('--disable-features=site-per-process')
        options.add_argument('--disable-background-networking')
        options.add_argument('--disable-component-update')
        options.add_argument('--disable-background-timer-throttling')
        options.add_argument('--disable-backgrounding-occluded-windows')
        options.add_argument('--disable-breakpad')
        options.add_argument('--disable-client-side-phishing-detection')
        options.add_argument('--disable-default-apps')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-domain-reliability')
        options.add_argument('--disable-hang-monitor')
        options.add_argument('--disable-ipc-flooding-protection')
        options.add_argument('--disable-popup-blocking')
        options.add_argument('--disable-prompt-on-repost')
        options.add_argument('--disable-renderer-backgrounding')
        options.add_argument('--disable-sync')
        options.add_argument('--disable-translate')
        options.add_argument('--metrics-recording-only')
        options.add_argument('--safebrowsing-disable-auto-update')
        options.add_argument('--mute-audio')
        
        # 针对headless模式的特殊选项
        if self.headless:
            options.add_argument('--headless=new')  # 使用新的headless模式
            options.add_argument('--disable-gpu')
            options.add_argument('--window-size=1920,1080')
        
        try:
            print("启动Chrome浏览器...")
            
            if self.driver_path:
                # 使用手动指定的ChromeDriver路径
                print(f"使用手动指定的ChromeDriver路径: {self.driver_path}")
                service = Service(executable_path=self.driver_path)
                self.driver = webdriver.Chrome(service=service, options=options)
            else:
                # 使用chromedriver_autoinstaller自动下载和安装ChromeDriver
                print("使用chromedriver_autoinstaller自动安装ChromeDriver...")
                
                # 自动安装ChromeDriver
                driver_path = chromedriver_autoinstaller.install()
                print(f"ChromeDriver安装成功，路径: {driver_path}")
                
                # 使用安装好的ChromeDriver启动浏览器
                service = Service(executable_path=driver_path)
                self.driver = webdriver.Chrome(service=service, options=options)
            
            # 设置等待时间
            self.wait = WebDriverWait(self.driver, 30)  # 30秒超时
            
            # 访问模型网页
            self.driver.get(self.url)
            
            # 最大化窗口
            self.driver.maximize_window()
            
            print("Chrome浏览器启动成功")
        except Exception as e:
            error_msg = f"启动Chrome浏览器失败: {e}\n"
            error_msg += "\n解决方案：\n"
            error_msg += "1. 确保已安装Chrome浏览器\n"
            error_msg += "2. 检查网络连接是否正常\n"
            error_msg += "3. 手动下载对应版本的ChromeDriver\n"
            error_msg += "4. 将chromedriver.exe放在项目目录或添加到系统PATH\n"
            error_msg += "5. 或在创建WebSeleniumClient时通过driver_path参数指定ChromeDriver路径\n"
            raise Exception(error_msg)
        
    def login_doubao(self) -> bool:
        """
        登录豆包网页
        豆包登录支持多种方式，这里主要处理扫码登录
        
        Returns:
            bool: 是否登录成功
        """
        if self.model != "doubao":
            raise ValueError("此登录方法仅适用于豆包模型")
        
        try:
            # 等待页面加载完成
            print("等待页面加载完成...")
            time.sleep(5)
            
            # 检查并关闭可能出现的弹窗
            print("检查并关闭可能出现的弹窗...")
            try:
                # 查找所有可能的关闭按钮
                close_buttons = self.driver.find_elements(By.CSS_SELECTOR, "button[class*='close'], button[semi-button-type='tertiary'], .semi-modal-close")
                for button in close_buttons:
                    if button.is_displayed() and button.is_enabled():
                        button.click()
                        print("已关闭一个弹窗")
                        time.sleep(2)
            except Exception as e:
                print(f"关闭弹窗时出错: {e}")
            
            # 检查是否已经登录
            try:
                print("检查豆包登录状态...")
                # 查找聊天输入框，如果存在则表示已登录
                self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "textarea[placeholder*='请输入']")))
                print("豆包已登录")
                return True
            except Exception as e:
                print(f"未登录，准备登录: {e}")
            
            # 查找登录按钮
            print("查找登录按钮...")
            
            # 先获取页面标题，确认是否在正确页面
            page_title = self.driver.title
            print(f"当前页面标题: {page_title}")
            
            # 尝试获取页面URL
            page_url = self.driver.current_url
            print(f"当前页面URL: {page_url}")
            
            # 1. 尝试通过多种选择器查找登录按钮
            login_selectors = [
                "button[data-testid*='login']",
                "button[class*='login']",
                "button[class*='to_login']",
                "button[class*='Login']",
                "button[class*='toLogin']",
                "button[data-testid='to_login_button']",
                "button[class*='login-btn']",
                ".login-btn-header",
                ".samantha-button-BghSMg",
                ".secondary-DFAUit"
            ]
            
            login_button = None
            for selector in login_selectors:
                try:
                    print(f"尝试选择器: {selector}")
                    login_button = self.driver.find_element(By.CSS_SELECTOR, selector)
                    if login_button.is_displayed() and login_button.is_enabled():
                        print("找到登录按钮")
                        break
                except Exception as e:
                    print(f"选择器 {selector} 失败: {e}")
                    continue
            
            # 2. 如果没找到，尝试通过文本内容查找
            if not login_button:
                print("尝试通过文本内容查找登录按钮...")
                try:
                    # 查找所有可见按钮
                    buttons = self.driver.find_elements(By.TAG_NAME, "button")
                    print(f"找到 {len(buttons)} 个按钮")
                    
                    # 常见的登录按钮文本
                    login_texts = ["登录", "去登录", "Sign in", "Log in"]
                    
                    for button in buttons:
                        try:
                            button_text = button.text.strip()
                            if any(login_text in button_text for login_text in login_texts):
                                if button.is_displayed() and button.is_enabled():
                                    login_button = button
                                    print(f"通过文本 '{button_text}' 找到登录按钮")
                                    break
                        except:
                            continue
                except Exception as e:
                    print(f"通过文本查找登录按钮失败: {e}")
            
            # 3. 如果还是没找到，尝试查找所有可点击元素
            if not login_button:
                print("尝试查找所有可点击元素...")
                try:
                    clickable_elements = self.driver.find_elements(By.CSS_SELECTOR, "[clickable='true'], [role='button'], a[href*='login']")
                    print(f"找到 {len(clickable_elements)} 个可点击元素")
                    
                    for element in clickable_elements:
                        if element.is_displayed() and element.is_enabled():
                            # 检查元素是否包含登录相关文本或属性
                            try:
                                element_html = element.get_attribute("outerHTML")
                                if any(keyword in element_html.lower() for keyword in ["login", "sign", "登录"]):
                                    login_button = element
                                    print("通过可点击元素找到登录相关元素")
                                    break
                            except:
                                continue
                except Exception as e:
                    print(f"查找可点击元素失败: {e}")
            
            if not login_button:
                print("未找到登录按钮，可能页面结构已更改")
                
                # 尝试刷新页面后重试
                print("尝试刷新页面后重试...")
                self.driver.refresh()
                time.sleep(5)
                
                # 再次尝试最简单的选择器
                try:
                    login_button = self.driver.find_element(By.CSS_SELECTOR, "button")
                    print("刷新后找到一个按钮，尝试点击...")
                except:
                    print("刷新后仍未找到按钮")
                    return False
            
            # 使用JavaScript点击登录按钮，避免被其他元素拦截
            print("点击登录按钮...")
            try:
                self.driver.execute_script("arguments[0].click();", login_button)
                print("登录按钮点击成功")
            except Exception as e:
                print(f"点击登录按钮失败: {e}")
                return False
            
            # 等待登录弹窗出现
            print("等待登录弹窗出现...")
            try:
                self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "div[class*='login-modal'], div[class*='login-wrap'], div[role='dialog']")))
                print("登录弹窗已出现")
            except Exception as e:
                print(f"未找到登录弹窗: {e}")
            
            # 豆包可能会显示扫码登录界面
            print("\n请使用手机豆包APP扫描页面上的二维码进行登录...")
            print("登录成功后请按Enter键继续...")
            
            # 等待用户确认登录成功
            input()
            
            # 验证是否登录成功
            print("验证登录是否成功...")
            
            # 登录成功后，豆包可能会重定向或刷新页面
            # 1. 先等待几秒，让页面完成跳转或刷新
            print("等待页面完成登录跳转...")
            time.sleep(5)
            
            # 2. 尝试刷新页面，确保获取最新状态
            print("刷新页面获取最新状态...")
            self.driver.refresh()
            time.sleep(5)
            
            # 3. 尝试多种聊天输入框选择器
            chat_input_selectors = [
                "textarea[placeholder*='请输入']",
                "textarea[placeholder*='输入']",
                "textarea[placeholder*='提问']",
                "textarea[data-testid*='input']",
                ".samantha-input",
                ".input-area",
                "textarea"  # 最后尝试所有textarea
            ]
            
            login_successful = False
            max_tries = 3
            for i in range(max_tries):
                try:
                    print(f"尝试第 {i+1}/{max_tries} 次检测登录状态...")
                    
                    for selector in chat_input_selectors:
                        try:
                            print(f"  尝试选择器: {selector}")
                            # 先等待元素出现
                            self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, selector)))
                            # 再等待元素可见
                            self.wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, selector)))
                            # 最后等待元素可交互
                            self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, selector)))
                            
                            print(f"  ✅ 找到聊天输入框，登录成功！")
                            login_successful = True
                            break
                        except Exception as e:
                            print(f"  ❌ 选择器 {selector} 失败: {e}")
                            continue
                    
                    if login_successful:
                        break
                    else:
                        if i < max_tries - 1:
                            print(f"  等待2秒后重试...")
                            time.sleep(2)
                except Exception as e:
                    print(f"  检测登录状态时出错: {e}")
                    if i < max_tries - 1:
                        print(f"  等待2秒后重试...")
                        time.sleep(2)
            
            # 4. 如果还是没找到，尝试检查页面是否显示登录成功的其他迹象
            if not login_successful:
                print("\n尝试通过其他方式检测登录状态...")
                
                # 检查页面标题
                new_title = self.driver.title
                print(f"当前页面标题: {new_title}")
                
                # 检查URL是否变化
                new_url = self.driver.current_url
                print(f"当前页面URL: {new_url}")
                
                # 检查是否有用户头像或用户名
                try:
                    user_elements = self.driver.find_elements(By.CSS_SELECTOR, ".user-avatar, .username, .account-info")
                    if user_elements:
                        print(f"找到 {len(user_elements)} 个用户相关元素，可能已登录")
                        login_successful = True
                except Exception as e:
                    print(f"检查用户元素失败: {e}")
                
                # 检查是否有登出按钮
                try:
                    logout_elements = self.driver.find_elements(By.CSS_SELECTOR, "button[class*='logout'], .logout-btn, a[href*='logout']")
                    if logout_elements:
                        print(f"找到登出按钮，已登录成功")
                        login_successful = True
                except Exception as e:
                    print(f"检查登出按钮失败: {e}")
            
            if login_successful:
                print("豆包登录成功！")
                return True
            else:
                print("登录验证失败，无法找到聊天输入框或其他登录成功迹象")
                return False
            
        except Exception as e:
            print(f"豆包登录失败: {e}")
            return False
    
    def send_message(self, message: str, files: List[str] = None) -> None:
        """
        发送消息给LLM
        
        Args:
            message: 要发送的消息
            files: 要上传的文件列表
        """
        if files:
            print(f"正在准备上传 {len(files)} 个文件...")
        
        if self.model == "doubao":
            try:
                # 查找输入框（支持多种选择器）
                print("查找聊天输入框...")
                input_selectors = [
                    "textarea[placeholder*='请输入']",
                    "textarea[placeholder*='输入']",
                    "textarea[placeholder*='提问']",
                    "textarea"
                ]
                
                input_box = None
                for selector in input_selectors:
                    try:
                        input_box = self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, selector)))
                        print(f"找到输入框，使用选择器: {selector}")
                        break
                    except Exception as e:
                        print(f"选择器 {selector} 查找输入框失败: {e}")
                        continue
                
                if not input_box:
                    raise ValueError("无法找到聊天输入框")
                
                # 确保输入框可见且可交互
                self.wait.until(EC.visibility_of(input_box))
                self.wait.until(EC.element_to_be_clickable(input_box))
                
                # 1. 上传文件（如果有）
                if files:
                    for file_path in files:
                        print(f"上传文件: {file_path}")
                        
                        # 查找文件上传输入框
                        try:
                            # 豆包的文件上传通常是隐藏的input[type='file']元素
                            # 先查找上传按钮
                            upload_button_selectors = [
                                "button[class*='upload']",
                                "input[type='file']",
                                "button[aria-label*='上传']",
                                "button[title*='上传']",
                                ".upload-btn",
                                ".file-upload"
                            ]
                            
                            upload_element = None
                            for selector in upload_button_selectors:
                                try:
                                    # 先尝试查找可见的上传按钮
                                    upload_elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                                    for elem in upload_elements:
                                        if elem.is_displayed():
                                            upload_element = elem
                                            print(f"找到可见的上传按钮，使用选择器: {selector}")
                                            break
                                    if upload_element:
                                        break
                                except Exception as e:
                                    print(f"选择器 {selector} 查找上传按钮失败: {e}")
                                    continue
                            
                            if not upload_element:
                                # 尝试直接查找所有input[type='file']元素
                                print("尝试直接查找input[type='file']元素...")
                                upload_elements = self.driver.find_elements(By.CSS_SELECTOR, "input[type='file']")
                                if upload_elements:
                                    upload_element = upload_elements[0]
                                    print("找到input[type='file']元素")
                                else:
                                    raise ValueError("无法找到文件上传元素")
                            
                            # 执行文件上传
                            print(f"正在上传文件: {file_path}")
                            
                            # 如果是input[type='file']元素，直接发送文件路径
                            if upload_element.tag_name.lower() == "input" and upload_element.get_attribute("type") == "file":
                                # 直接发送文件路径
                                upload_element.send_keys(file_path)
                                print(f"文件 {os.path.basename(file_path)} 上传成功")
                            else:
                                # 如果是按钮，先点击按钮打开文件选择对话框
                                # 然后查找input[type='file']元素并发送文件路径
                                upload_element.click()
                                print("点击上传按钮，打开文件选择对话框")
                                
                                # 等待文件选择对话框相关元素出现
                                time.sleep(2)
                                
                                # 查找input[type='file']元素
                                file_input_elements = self.driver.find_elements(By.CSS_SELECTOR, "input[type='file']")
                                if file_input_elements:
                                    file_input = file_input_elements[0]
                                    file_input.send_keys(file_path)
                                    print(f"文件 {os.path.basename(file_path)} 上传成功")
                                else:
                                    raise ValueError("无法找到文件输入元素")
                            
                            # 等待文件上传完成
                            print("等待文件上传完成...")
                            time.sleep(3)
                            
                        except Exception as e:
                            print(f"上传文件 {file_path} 失败: {e}")
                            print("继续执行，尝试发送消息...")
                
                # 2. 输入消息
                print(f"向输入框发送消息: {message[:50]}...")
                input_box.clear()  # 清空输入框
                input_box.send_keys(message)
                
                # 3. 发送消息（尝试多种方式）
                print("发送消息...")
                try:
                    # 方式1: 按回车键发送
                    input_box.send_keys(Keys.RETURN)
                    print("使用回车键发送消息成功")
                except Exception as e:
                    print(f"使用回车键发送失败: {e}")
                    # 方式2: 查找发送按钮并点击
                    try:
                        send_selectors = [
                            "button[class*='send']",
                            "button[class*='submit']",
                            "button[type='submit']",
                            ".send-btn",
                            "button[aria-label*='发送']",
                            "button[title*='发送']"
                        ]
                        
                        send_button = None
                        for selector in send_selectors:
                            try:
                                send_button = self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, selector)))
                                if send_button.is_displayed() and send_button.is_enabled():
                                    break
                            except:
                                continue
                        
                        if send_button:
                            send_button.click()
                            print("使用发送按钮发送消息成功")
                        else:
                            raise ValueError("无法找到发送按钮")
                    except Exception as e2:
                        print(f"使用发送按钮发送失败: {e2}")
                        # 方式3: 使用JavaScript发送
                        try:
                            self.driver.execute_script("arguments[0].value = arguments[1];", input_box, message)
                            self.driver.execute_script("arguments[0].dispatchEvent(new Event('input', { bubbles: true }));", input_box)
                            self.driver.execute_script("arguments[0].dispatchEvent(new Event('keydown', { bubbles: true, key: 'Enter' }));", input_box)
                            self.driver.execute_script("arguments[0].dispatchEvent(new Event('keyup', { bubbles: true, key: 'Enter' }));", input_box)
                            print("使用JavaScript发送消息成功")
                        except Exception as e3:
                            raise Exception(f"所有发送方式均失败: {e3}")
            except Exception as e:
                print(f"发送消息失败: {e}")
                raise
        else:
            raise ValueError(f"不支持的模型: {self.model}")
    
    def get_response(self) -> str:
        """
        获取LLM的回复
        
        Returns:
            str: LLM的回复内容
        """
        if self.model == "doubao":
            try:
                print("开始获取AI回复...")
                
                # 增加等待时间，让豆包有足够的时间生成回复（分析PDF需要更长时间）
                print("等待回复生成...")
                total_wait_time = 0
                max_wait_time = 180  # 最大等待180秒，PDF分析需要更多时间
                
                # 记录之前获取到的回复，用于检测回复是否在增长
                previous_response = ""
                
                while total_wait_time < max_wait_time:
                    print(f"已等待 {total_wait_time} 秒，还需等待 {max_wait_time - total_wait_time} 秒...")
                    time.sleep(10)  # 每次等待10秒，更频繁地检查回复
                    total_wait_time += 10
                    
                    # 获取当前页面的所有可见文本，作为最后的备选
                    try:
                        full_page_text = self.driver.find_element(By.TAG_NAME, "body").text
                    except:
                        full_page_text = ""
                    
                    # 1. 查找聊天容器，包含所有聊天记录
                    chat_container_selectors = [
                        "div[class*='chat-container'], div[class*='conversation-container']",
                        "div[class*='message-list'], div[class*='chat-list']",
                        "main[role='main']",
                        "div[id*='chat']",
                        "body > div > div > div:nth-child(2)"  # 最后尝试通用选择器
                    ]
                    
                    chat_container = None
                    for selector in chat_container_selectors:
                        try:
                            containers = self.driver.find_elements(By.CSS_SELECTOR, selector)
                            if containers:
                                # 选择包含最多文本内容的容器
                                chat_container = max(containers, key=lambda c: len(c.text))
                                print(f"找到聊天容器，使用选择器: {selector}")
                                break
                        except Exception as e:
                            print(f"选择器 {selector} 查找聊天容器失败: {e}")
                            continue
                    
                    if not chat_container:
                        print("未找到聊天容器，尝试从页面文本提取...")
                        # 从页面文本尝试提取AI回复
                        if full_page_text:
                            # 查找包含PDF分析关键词的段落
                            lines = full_page_text.splitlines()
                            ai_response_lines = []
                            capturing = False
                            
                            for line in lines:
                                # 开始捕获AI回复
                                if any(keyword in line for keyword in ["豆包", "AI", "分析", "总结", "提取"]):
                                    capturing = True
                                
                                if capturing:
                                    ai_response_lines.append(line)
                                    
                                # 停止捕获（如果遇到用户输入的提示）
                                if "请输入" in line or "提问" in line or len(ai_response_lines) > 50:
                                    break
                            
                            if ai_response_lines:
                                ai_response = "\n".join(ai_response_lines)
                                if len(ai_response) > 100:
                                    print("从页面文本中提取到AI回复！")
                                    return ai_response
                        continue
                    
                    # 2. 直接从聊天容器获取文本，避免复杂的消息元素查找
                    container_text = chat_container.text
                    if not container_text:
                        print("聊天容器没有文本内容，继续等待...")
                        continue
                    
                    # 3. 智能提取AI回复
                    print("从聊天容器提取AI回复...")
                    
                    # 豆包的消息顺序：用户消息 -> AI回复
                    # 我们需要找到最新的AI回复，通常在用户消息之后
                    
                    # 查找用户消息的位置（包含"请帮我分析这个PDF文件"的消息）
                    user_query = "请帮我分析这个PDF文件"
                    if user_query not in container_text:
                        user_query = "请分析我刚刚上传的PDF文件"
                    
                    query_index = container_text.find(user_query)
                    if query_index == -1:
                        print("未找到用户查询，尝试其他方式提取...")
                        # 尝试查找包含PDF分析关键词的段落
                        lines = container_text.splitlines()
                        for i, line in enumerate(lines):
                            if any(keyword in line for keyword in ["PDF", "文件", "分析", "总结", "提取"]):
                                # 从这里开始提取后面的内容
                                ai_response = "\n".join(lines[i:])
                                if len(ai_response) > 50:
                                    print("找到PDF相关内容，返回作为AI回复！")
                                    return ai_response
                        continue
                    
                    # 从用户消息之后开始提取AI回复
                    ai_response = container_text[query_index + len(user_query):].strip()
                    
                    # 过滤掉无关内容
                    # 查找结束标记（如输入框提示、其他按钮文本等）
                    end_markers = ["请输入", "提问", "新对话", "历史对话", "手机版对话"]
                    for marker in end_markers:
                        end_index = ai_response.find(marker)
                        if end_index != -1:
                            ai_response = ai_response[:end_index].strip()
                            break
                    
                    # 清理回复内容
                    ai_response = ai_response.strip()
                    
                    # 4. 验证AI回复的质量
                    if ai_response:
                        print(f"\n提取到的AI回复信息:")
                        print(f"  文本长度: {len(ai_response)} 字符")
                        print(f"  前150字符: {ai_response[:150]}...")
                        
                        # 检查是否包含PDF分析相关关键词
                        pdf_keywords = ["分析", "总结", "提取", "关键", "观点", "内容", "PDF", "文件"]
                        has_pdf_keywords = any(keyword in ai_response for keyword in pdf_keywords)
                        
                        # 接受以下情况的回复：
                        # 1. 长文本回复（> 200字符）
                        # 2. 包含PDF关键词且长度适中（> 80字符）
                        # 3. 回复在增长（说明AI还在生成，暂时不返回）
                        if len(ai_response) > 200:
                            print("  ✅ 找到完整的长文本AI回复！")
                            return ai_response
                        elif has_pdf_keywords and len(ai_response) > 80:
                            print("  ✅ 找到包含PDF关键词的AI回复！")
                            return ai_response
                        elif len(ai_response) > len(previous_response):
                            print("  ⏳ AI回复正在生成中，继续等待...")
                            previous_response = ai_response
                        elif len(ai_response) > 50:
                            print("  ✅ 找到符合条件的AI回复！")
                            return ai_response
                
                # 如果等待超时，返回之前获取到的最佳回复
                if previous_response and len(previous_response) > 50:
                    print("\n等待超时，但已获取到部分AI回复，返回已生成的内容...")
                    return previous_response
                
                # 如果没有获取到有效回复，尝试从页面文本提取
                if full_page_text:
                    print("\n等待超时，尝试从完整页面文本提取...")
                    # 查找包含PDF分析关键词的段落
                    lines = full_page_text.splitlines()
                    for i, line in enumerate(lines):
                        if any(keyword in line for keyword in ["PDF", "文件", "分析", "总结", "提取"]):
                            # 从这里开始提取后面的50行
                            ai_response = "\n".join(lines[i:i+50])
                            if len(ai_response) > 100:
                                print("从页面文本中提取到AI回复！")
                                return ai_response
                
                # 最后的备选方案：返回友好提示
                print("\n等待超时，AI可能还在分析中...")
                
                # 尝试获取页面截图用于调试
                screenshot_path = "debug_screenshot.png"
                self.driver.save_screenshot(screenshot_path)
                print(f"已保存调试截图到: {screenshot_path}")
                
                return "豆包正在分析PDF，请手动查看浏览器中的完整分析结果。\n\n" + \
                       "分析完成后，您可以：\n" + \
                       "1. 点击分析结果右下角的'复制'按钮\n" + \
                       "2. 在豆包页面完成分析后，运行 copy_doubao_result.py 保存结果到文件\n\n" + \
                       "注意：PDF分析需要较长时间，请耐心等待豆包完成分析。"
                
            except Exception as e:
                print(f"获取回复失败: {e}")
                # 尝试获取页面截图用于调试
                screenshot_path = "debug_screenshot.png"
                self.driver.save_screenshot(screenshot_path)
                print(f"已保存调试截图到: {screenshot_path}")
                
                # 返回友好的错误信息
                return f"获取回复时发生错误: {str(e)}\n\n" + \
                       "请手动查看浏览器中的分析结果，或重试程序。\n\n" + \
                       "错误详情已保存到调试截图中。"
            
        else:
            raise ValueError(f"不支持的模型: {self.model}")
    
    def close_browser(self) -> None:
        """
        关闭浏览器
        """
        if self.driver:
            self.driver.quit()
            self.driver = None
            self.wait = None
    
    def __enter__(self):
        """
        上下文管理器入口，启动浏览器
        """
        self.start_browser()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """
        上下文管理器出口，关闭浏览器
        """
        self.close_browser()
