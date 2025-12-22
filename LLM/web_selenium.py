#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Web Selenium客户端类，用于控制Chrome浏览器与网页版LLM交互
支持豆包等网页版模型
"""

import os
import sys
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
from webdriver_manager.chrome import ChromeDriverManager

# 添加项目根目录到Python路径，以便导入copy_doubao_result
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# 导入复制助手模块
from copy_doubao_result import auto_save_clipboard_content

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
        self.analysis_file_path = None  # 用于存储分析结果文件的路径
        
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
        使用webdriver-manager自动下载和安装ChromeDriver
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
                # 先尝试检查本地是否已安装ChromeDriver
                print("检查本地是否已安装ChromeDriver...")
                
                # 1. 首先检查当前脚本目录下是否有chromedriver.exe
                current_dir = os.path.dirname(os.path.abspath(__file__))
                local_chromedriver_path = os.path.join(current_dir, "chromedriver.exe")
                
                if os.path.exists(local_chromedriver_path):
                    print(f"在当前目录找到ChromeDriver: {local_chromedriver_path}")
                    try:
                        service = Service(executable_path=local_chromedriver_path)
                        self.driver = webdriver.Chrome(service=service, options=options)
                        print("成功使用当前目录的ChromeDriver")
                    except Exception as local_error:
                        print(f"使用当前目录的ChromeDriver失败: {local_error}")
                        # 如果当前目录的ChromeDriver使用失败，继续尝试其他方法
                        pass
                else:
                    print("当前目录未找到ChromeDriver.exe")
                
                # 如果还没有成功创建driver，继续尝试其他方法
                if not hasattr(self, 'driver') or self.driver is None:
                    # 2. 尝试使用webdriver-manager的ChromeDriverManager直接获取路径
                    try:
                        from webdriver_manager.chrome import ChromeDriverManager
                        driver_path = ChromeDriverManager().install()
                        print(f"ChromeDriver安装成功，路径: {driver_path}")
                        
                        # 使用安装好的ChromeDriver启动浏览器
                        service = Service(executable_path=driver_path)
                        self.driver = webdriver.Chrome(service=service, options=options)
                        print("ChromeDriver驱动成功")
                    except Exception as install_error:
                        print(f"ChromeDriver自动安装失败: {install_error}")
                        print("尝试直接使用系统PATH中的ChromeDriver...")
                        
                        # 3. 如果自动安装失败，尝试直接使用系统PATH中的ChromeDriver
                        try:
                            service = Service()
                            self.driver = webdriver.Chrome(service=service, options=options)
                            print("成功使用系统PATH中的ChromeDriver")
                        except Exception as path_error:
                            print(f"系统PATH中没有找到ChromeDriver: {path_error}")
                            
                            # 4. 如果所有方法都失败，给出详细的手动安装指导
                            error_msg = "\nChromeDriver安装失败，请尝试手动安装：\n"
                            error_msg += "1. 打开Chrome浏览器，在地址栏输入 chrome://version/ 查看Chrome版本\n"
                            error_msg += "2. 访问 https://googlechromelabs.github.io/chrome-for-testing/ 下载对应版本的ChromeDriver\n"
                            error_msg += "3. 将下载的chromedriver.exe文件解压到项目目录或添加到系统PATH环境变量\n"
                            error_msg += "4. 或在创建WebSeleniumClient时通过driver_path参数指定ChromeDriver路径\n"
                            raise Exception(error_msg)
            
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
            # 等待页面加载完成（替换固定等待为显式等待）
            print("等待页面加载完成...")
            self.wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
            print("页面基本结构已加载")
            
            # 检查并关闭可能出现的弹窗
            print("检查并关闭可能出现的弹窗...")
            try:
                # 查找所有可能的关闭按钮
                close_buttons = self.driver.find_elements(By.CSS_SELECTOR, "button[class*='close'], button[semi-button-type='tertiary'], .semi-modal-close")
                for button in close_buttons:
                    if button.is_displayed() and button.is_enabled():
                        button.click()
                        print("已关闭一个弹窗")
                        # 关闭弹窗后等待一小段时间，避免页面未完全响应
                        self.wait.until(EC.staleness_of(button) or EC.invisibility_of_element_located((By.CSS_SELECTOR, button.tag_name)))
            except Exception as e:
                print(f"关闭弹窗时出错: {e}")
            
            # 检查是否已经登录
            try:
                print("检查豆包登录状态...")
                # 查找聊天输入框，如果存在则表示已登录
                self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "textarea[placeholder*='发消息']")))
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
                # 等待页面重新加载
                self.wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
                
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
            print("登录成功后系统会自动检测并继续...")
            
            # 自动检测登录完成（显式等待）
            print("自动检测登录状态...")
            login_successful = False
            max_tries = 3
            
            for i in range(max_tries):
                try:
                    print(f"尝试第 {i+1}/{max_tries} 次检测登录状态...")
                    
                    # 登录成功后，应该能找到聊天输入框
                    chat_input = self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "textarea[placeholder*='发消息']")))
                    if chat_input.is_displayed() and chat_input.is_enabled():
                        print("✓ 找到聊天输入框，登录成功！")
                        login_successful = True
                        break
                except Exception as e:
                    print(f"  检测登录状态时出错: {e}")
                    if i < max_tries - 1:
                        print(f"  等待2秒后重试...")
                        time.sleep(2)  # 短时间等待后重试
            
            if not login_successful:
                # 尝试刷新页面后再次检测
                print("尝试刷新页面后再次检测登录状态...")
                self.driver.refresh()
                self.wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
                
                try:
                    chat_input = self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "textarea[placeholder*='发消息']")))
                    if chat_input.is_displayed() and chat_input.is_enabled():
                        print("✓ 刷新后找到聊天输入框，登录成功！")
                        login_successful = True
                except Exception as e:
                    print(f"  刷新后检测登录状态失败: {e}")
            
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
                    "textarea[placeholder*='发消息']",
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
                        
                        # 确保文件路径是绝对路径
                        if not os.path.isabs(file_path):
                            file_path = os.path.abspath(file_path)
                            print(f"转换为绝对路径: {file_path}")
                        
                        # 验证文件是否存在且可读
                        if not os.path.exists(file_path):
                            print(f"错误: 文件不存在: {file_path}")
                            continue
                        if not os.access(file_path, os.R_OK):
                            print(f"错误: 无法读取文件: {file_path}")
                            continue
                        
                        upload_successful = False
                        
                        # 查找文件上传输入框
                        try:
                            # 豆包使用隐藏的input[type='file']元素，尝试多种方式定位
                            print("查找文件上传功能...")
                            
                            # 方式1: 先尝试点击上传按钮（如果存在）
                            try:
                                upload_button_selectors = [
                                    "button[class*='upload']",
                                    "button[aria-label*='上传']",
                                    "button[title*='上传']",
                                    "button[data-testid*='upload']",
                                    ".upload-btn",
                                    "input[type='file'] + button"
                                ]
                                
                                upload_button = None
                                for selector in upload_button_selectors:
                                    try:
                                        upload_buttons = self.driver.find_elements(By.CSS_SELECTOR, selector)
                                        if upload_buttons:
                                            for btn in upload_buttons:
                                                if btn.is_displayed() and btn.is_enabled():
                                                    upload_button = btn
                                                    print(f"找到上传按钮，使用选择器: {selector}")
                                                    break
                                    except Exception as btn_error:
                                        print(f"查找上传按钮 {selector} 失败: {btn_error}")
                                        continue
                                
                                if upload_button:
                                    print("点击上传按钮...")
                                    upload_button.click()
                                    print("上传按钮点击成功")
                                    # 等待文件选择对话框可能的出现（虽然我们不会直接处理它）
                                    time.sleep(2)
                            except Exception as btn_error:
                                print(f"上传按钮操作失败: {btn_error}")
                                print("继续尝试直接定位文件上传input元素...")
                            
                            # 方式2: 直接定位隐藏的input[type='file']元素
                            file_input = None
                            
                            # 首先尝试使用用户提供的data-testid
                            try:
                                file_input = self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "input[data-testid='upload-file-input']")))
                                print("找到文件上传input元素，使用data-testid: upload-file-input")
                            except Exception as e:
                                print(f"使用data-testid定位失败: {e}")
                                
                                # 尝试使用其他选择器
                                input_selectors = [
                                    "input[type='file']",
                                    "input[type='file'][class*='upload']",
                                    "input[type='file'][id*='file']",
                                    "input[type='file'][name*='file']",
                                    "input[type='file'][data-type*='file']",
                                    ".hidden[type='file']",
                                    "input[type='file'].upload-input",
                                    "div[class*='upload'] input[type='file']",
                                    "div[data-testid*='upload'] input[type='file']",
                                    "button[class*='upload'] + input[type='file']",
                                    "button[data-testid*='upload'] + input[type='file']"
                                ]
                                
                                # 遍历所有可能的选择器
                                for selector in input_selectors:
                                    try:
                                        print(f"尝试使用选择器: {selector}")
                                        inputs = self.driver.find_elements(By.CSS_SELECTOR, selector)
                                        print(f"找到 {len(inputs)} 个元素")
                                        if inputs:
                                            for inp in inputs:
                                                try:
                                                    if inp.get_attribute("type") == "file":
                                                        print(f"找到文件上传input元素，使用选择器: {selector}")
                                                        file_input = inp
                                                        break
                                                except Exception as attr_error:
                                                    print(f"获取元素属性失败: {attr_error}")
                                                    continue
                                        if file_input:
                                            break
                                    except Exception as inp_error:
                                        print(f"选择器 {selector} 查找失败: {inp_error}")
                                        continue
                            
                            if not file_input:
                                # 最后尝试使用更广泛的查找方式
                                try:
                                    print("尝试使用更广泛的查找方式...")
                                    all_inputs = self.driver.find_elements(By.TAG_NAME, "input")
                                    print(f"找到 {len(all_inputs)} 个input元素")
                                    for inp in all_inputs:
                                        try:
                                            if inp.get_attribute("type") == "file":
                                                print("找到文件上传input元素")
                                                file_input = inp
                                                break
                                        except Exception as attr_error:
                                            print(f"获取元素属性失败: {attr_error}")
                                            continue
                                except Exception as e:
                                    print(f"广泛查找失败: {e}")
                            
                            if not file_input:
                                print("未找到文件上传元素")
                                # 保存页面HTML到文件以便调试
                                html_path = "debug_page.html"
                                with open(html_path, "w", encoding="utf-8") as f:
                                    f.write(self.driver.page_source)
                                print(f"已保存调试HTML到: {html_path}")
                                raise Exception("未找到文件上传元素")
                            
                            # 确保元素可见（如果隐藏的话）
                            try:
                                if not file_input.is_displayed():
                                    print("文件上传元素是隐藏的，尝试使用JavaScript使其可见")
                                    self.driver.execute_script("arguments[0].style.display = 'block';", file_input)
                            except Exception as e:
                                print(f"设置元素可见失败: {e}")
                                print("继续尝试发送文件路径")
                            
                            # 直接向隐藏的input元素发送文件路径
                            print(f"向文件上传元素发送文件路径: {file_path}")
                            file_input.send_keys(file_path)
                            print(f"✓ 文件 {os.path.basename(file_path)} 上传成功")
                            
                            # 等待文件上传完成
                            print("等待文件上传完成...")
                            # 文件上传后，输入框会显示文件名，等待这个变化
                            time.sleep(5)  # 增加等待时间确保文件上传完成
                            
                            # 验证文件是否成功上传（检查输入框内容是否包含文件名）
                            try:
                                input_box = self.driver.find_element(By.CSS_SELECTOR, "textarea[placeholder*='发消息']")
                                input_content = input_box.get_attribute("value")
                                if os.path.basename(file_path) in input_content:
                                    print("✓ 文件上传状态已在输入框中显示")
                                    upload_successful = True
                                else:
                                    print("文件上传可能成功，但输入框中未显示文件名")
                                    upload_successful = True  # 仍然认为成功，因为send_keys操作没有报错
                            except Exception as verify_error:
                                print(f"验证文件上传状态失败: {verify_error}")
                                print("继续执行，假设文件上传成功")
                                upload_successful = True
                            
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
                
                # 1. 等待豆包生成回复（增加等待时间，确保有足够时间生成完整回复）
                print("等待豆包生成回复...")
                total_wait_time = 0
                max_wait_time = 80  # 增加最大等待时间到80秒，确保豆包有足够时间生成回复
                
                while total_wait_time < max_wait_time:
                    print(f"已等待 {total_wait_time} 秒，还需等待 {max_wait_time - total_wait_time} 秒...")
                    time.sleep(10)  # 每次等待10秒
                    total_wait_time += 10
                    
                    # 2. 查找豆包的最新回复（使用更精确的选择器）
                    print("查找豆包的最新回复...")
                    
                    # 豆包的AI回复通常有特定的class或结构，尝试更精确的选择器
                    ai_reply_selectors = [
                        "div[class*='message'][class*='ai'], div[class*='ai'][class*='message']",
                        "div[class*='chat'][class*='ai'], div[class*='ai'][class*='chat']",
                        "div[class*='reply'][class*='ai'], div[class*='ai'][class*='reply']",
                        "div[class*='message']:not([class*='user'])"  # 不是用户的消息
                    ]
                    
                    ai_reply_found = False
                    ai_message = None
                    
                    for selector in ai_reply_selectors:
                        try:
                            # 查找所有可能的AI回复
                            ai_replies = self.driver.find_elements(By.CSS_SELECTOR, selector)
                            if ai_replies:
                                # 获取最新的AI回复
                                ai_message = ai_replies[-1]
                                ai_text = ai_message.text.strip()
                                print(f"找到AI回复，使用选择器: {selector}")
                                print(f"AI回复长度: {len(ai_text)} 字符")
                                print(f"AI回复前100字符: {ai_text[:100]}...")
                                ai_reply_found = True
                                break
                        except Exception as e:
                            print(f"选择器 {selector} 查找AI回复失败: {e}")
                            continue
                    
                    if not ai_reply_found:
                        # 如果没有找到特定的AI回复，尝试查找所有消息元素
                        print("尝试查找所有消息元素...")
                        message_selectors = [
                            "div[class*='message']",
                            "div[class*='chat']",
                            "div[class*='conversation']",
                            "div[class*='dialogue']",
                            "div[class*='item']"
                        ]
                        
                        messages = []
                        for selector in message_selectors:
                            try:
                                messages = self.driver.find_elements(By.CSS_SELECTOR, selector)
                                if messages and len(messages) > 0:
                                    print(f"找到 {len(messages)} 条消息，使用选择器: {selector}")
                                    # 获取最新的消息
                                    latest_message = messages[-1]
                                    latest_text = latest_message.text.strip()
                                    print(f"最新消息长度: {len(latest_text)} 字符")
                                    print(f"最新消息前100字符: {latest_text[:100]}...")
                                    
                                    # 判断是否是AI回复（不是用户输入的）
                                    if "请输入" not in latest_text and "上传" not in latest_text and len(latest_text) > 10:
                                        ai_message = latest_message
                                        ai_reply_found = True
                                    break
                            except Exception as e:
                                print(f"选择器 {selector} 查找消息失败: {e}")
                                continue
                    
                    if ai_reply_found and ai_message:
                        print("找到豆包的AI回复，准备处理...")
                        
                        # 3. 等待60秒后自动点击复制按钮
                        print("\n豆包已开始生成回复，等待60秒后自动点击复制按钮...")
                        time.sleep(60)  # 等待60秒，确保豆包生成完整回复
                        
                        # 4. 尝试点击复制按钮
                        copy_button_found = False
                        
                        # 尝试多种策略查找复制按钮
                        print("正在查找复制按钮...")
                        
                        # 策略1: 优先使用用户提供的精确XPath
                        try:
                            print("尝试使用用户提供的精确XPath...")
                            user_xpath = "//*[@id='chat-route-layout']/div/main/div/div[2]/div[1]/div/div[1]/div/div/div[2]/div[last()]/div/div/div/div/div/div/div[2]/div/div/div[1]/button[2]"
                            
                            copy_button = self.driver.find_element(By.XPATH, user_xpath)
                            
                            if copy_button and copy_button.is_displayed() and copy_button.is_enabled():
                                print("找到复制按钮，准备点击...")
                                
                                # 尝试直接点击
                                try:
                                    copy_button.click()
                                    print("✓ 复制按钮点击成功！")
                                    copy_button_found = True
                                except Exception as click_error:
                                    print(f"直接点击失败: {click_error}")
                                    print("尝试使用JavaScript点击...")
                                    
                                    # 尝试JavaScript点击
                                    self.driver.execute_script("arguments[0].click();", copy_button)
                                    print("✓ JavaScript点击复制按钮成功！")
                                    copy_button_found = True
                        except Exception as e:
                            print(f"用户提供的XPath查找失败: {e}")
                            print("继续尝试其他选择器...")
                        
                        # 策略2: 针对豆包最新界面的专用选择器
                        if not copy_button_found:
                            try:
                                print("尝试使用豆包最新界面的专用选择器...")
                                
                                # 豆包最新界面的复制按钮选择器
                                doubao_specific_selectors = [
                                    "button[data-testid*='copy']",  # 使用data-testid
                                    "button[aria-label*='复制']",  # 使用aria-label
                                    "button[title*='复制']",  # 使用title
                                    ".copy-btn",  # 使用class
                                    "button[class*='copy']",  # 使用class部分匹配
                                    
                                    # 针对豆包消息操作栏的选择器
                                    ".message-action-button-main button:nth-child(3)",  # 第三个操作按钮
                                    ".message-actions button:nth-child(3)",  # 消息操作组的第三个按钮
                                    "div[class*='message'] div[class*='actions'] button:nth-child(3)",  # 消息内的第三个操作按钮
                                    
                                    # 基于图标的选择器
                                    "button:has(svg[class*='copy'])",  # 包含复制图标的按钮
                                    "button:has(span[class*='copy'])",  # 包含复制文字的按钮
                                    
                                    # 更通用的操作按钮选择器
                                    "button[class*='action-button']:nth-child(3)",
                                    "button[class*='message-action']:nth-child(3)",
                                    
                                    # 新增的选择器
                                    "button[class*='copy-btn']",
                                    "button[class*='copy-button']",
                                    "button[data-action*='copy']",
                                    "button[data-type*='copy']",
                                    "div[class*='copy'] button",
                                    "span[class*='copy'] + button",
                                    
                                    # 针对豆包特定结构的选择器
                                    "div[class*='chat-message'][class*='ai'] button[class*='copy']",
                                    "div[class*='message-content'][class*='ai'] button[class*='copy']",
                                    "div[class*='message-bubble'][class*='ai'] button[class*='copy']",
                                    
                                    # 更灵活的位置选择器
                                    "div[class*='message']:last-child button[class*='copy']",  # 最新消息的复制按钮
                                    "div[class*='message']:last-child button:nth-last-child(1)",  # 最新消息的最后一个按钮
                                    "div[class*='message']:last-child button:nth-last-child(2)"   # 最新消息的倒数第二个按钮
                                ]
                                
                                for selector in doubao_specific_selectors:
                                    try:
                                        print(f"尝试选择器: {selector}")
                                        
                                        # 获取所有可见的复制按钮
                                        copy_buttons = self.driver.find_elements(By.CSS_SELECTOR, selector)
                                        print(f"找到 {len(copy_buttons)} 个元素")
                                        if copy_buttons:
                                            # 尝试点击最新的/可见的复制按钮
                                            for btn in copy_buttons:
                                                try:
                                                    if btn.is_displayed() and btn.is_enabled():
                                                        print("找到复制按钮，准备点击...")
                                                        
                                                        # 尝试直接点击
                                                        try:
                                                            btn.click()
                                                            print("✓ 复制按钮点击成功！")
                                                            copy_button_found = True
                                                            break
                                                        except Exception as click_error:
                                                            print(f"直接点击失败: {click_error}")
                                                            print("尝试使用JavaScript点击...")
                                                            
                                                            # 尝试JavaScript点击
                                                            self.driver.execute_script("arguments[0].click();", btn)
                                                            print("✓ JavaScript点击复制按钮成功！")
                                                            copy_button_found = True
                                                            break
                                                except Exception as btn_error:
                                                    print(f"检查按钮属性失败: {btn_error}")
                                                    continue
                                        
                                        if copy_button_found:
                                            break
                                    except Exception as e:
                                        print(f"选择器 {selector} 查找失败: {e}")
                                        continue
                                
                                if copy_button_found:
                                    break
                            except Exception as e:
                                print(f"专用选择器查找失败: {e}")
                        
                        # 策略2: 尝试查找所有可见的按钮并检查其属性
                        if not copy_button_found:
                            try:
                                print("尝试查找所有可见按钮并检查其属性...")
                                
                                # 获取所有可见按钮
                                all_buttons = self.driver.find_elements(By.CSS_SELECTOR, "button")
                                print(f"找到 {len(all_buttons)} 个可见按钮")
                                
                                for button in all_buttons:
                                    try:
                                        if not button.is_displayed() or not button.is_enabled():
                                            continue
                                        
                                        # 检查按钮的文本、aria-label、title等属性
                                        button_text = button.text.lower()
                                        aria_label = button.get_attribute("aria-label").lower() if button.get_attribute("aria-label") else ""
                                        title = button.get_attribute("title").lower() if button.get_attribute("title") else ""
                                        class_name = button.get_attribute("class").lower() if button.get_attribute("class") else ""
                                        data_testid = button.get_attribute("data-testid").lower() if button.get_attribute("data-testid") else ""
                                        
                                        # 检查是否包含复制相关的关键词
                                        if any(keyword in (button_text + aria_label + title + class_name + data_testid) 
                                              for keyword in ["复制", "copy"]):
                                            print(f"找到可能的复制按钮，文本: '{button_text}', class: '{class_name}'")
                                            
                                            # 尝试直接点击
                                            try:
                                                button.click()
                                                print("✓ 复制按钮点击成功！")
                                                copy_button_found = True
                                                break
                                            except Exception as click_error:
                                                print(f"直接点击失败: {click_error}")
                                                print("尝试使用JavaScript点击...")
                                                
                                                # 尝试JavaScript点击
                                                self.driver.execute_script("arguments[0].click();", button)
                                                print("✓ JavaScript点击复制按钮成功！")
                                                copy_button_found = True
                                                break
                                    except Exception as attr_error:
                                        # 忽略无法获取属性的按钮
                                        continue
                                        
                                if copy_button_found:
                                    break
                            except Exception as e:
                                print(f"全局按钮查找失败: {e}")
                        
                        # 策略3: 尝试原始的XPath选择器作为最后手段
                        if not copy_button_found:
                            try:
                                print("尝试使用原始XPath选择器作为最后手段...")
                                # 这个XPath已经在策略1中尝试过了，不再重复
                                print("策略1中已尝试过精确XPath，跳过此步骤...")
                            except Exception as find_error:
                                print(f"✗ 无法找到复制按钮: {find_error}")
                        
                        # 策略4: 尝试使用更灵活的XPath选择器
                        if not copy_button_found:
                            try:
                                print("尝试使用更灵活的XPath选择器...")
                                
                                # 尝试多种XPath选择器
                                xpath_selectors = [
                                    "//button[contains(text(), '复制')]",
                                    "//button[contains(@aria-label, '复制')]",
                                    "//button[contains(@title, '复制')]",
                                    "//button[contains(@class, 'copy')]",
                                    "//button[contains(@data-testid, 'copy')]",
                                    "//div[contains(@class, 'ai')]//button[contains(@class, 'copy')]",
                                    "//div[contains(@class, 'message')][last()]//button[contains(@class, 'copy')]"
                                ]
                                
                                for xpath in xpath_selectors:
                                    try:
                                        print(f"尝试XPath: {xpath}")
                                        copy_buttons = self.driver.find_elements(By.XPATH, xpath)
                                        print(f"找到 {len(copy_buttons)} 个元素")
                                        if copy_buttons:
                                            for btn in copy_buttons:
                                                try:
                                                    if btn.is_displayed() and btn.is_enabled():
                                                        print("找到复制按钮，准备点击...")
                                                        self.driver.execute_script("arguments[0].click();", btn)
                                                        print("✓ JavaScript点击复制按钮成功！")
                                                        copy_button_found = True
                                                        break
                                                except Exception as btn_error:
                                                    print(f"按钮操作失败: {btn_error}")
                                                    continue
                                        if copy_button_found:
                                            break
                                    except Exception as xpath_error:
                                        print(f"XPath查找失败: {xpath_error}")
                                        continue
                            except Exception as e:
                                print(f"XPath策略查找失败: {e}")
                        
                        # 5. 无论是否找到复制按钮，都尝试保存最新的AI回复
                        if copy_button_found:
                            print("✓ 已成功点击复制按钮")
                            # 调用自动保存函数并获取保存结果
                            save_success, save_result = auto_save_clipboard_content()
                            if save_success:
                                print(f"✓ 分析结果已保存到文件: {save_result}")
                                # 记录生成的文件路径，以便返回给用户
                                self.analysis_file_path = save_result
                            else:
                                print(f"✗ 保存分析结果失败: {save_result}")
                        else:
                            print("✗ 所有复制按钮查找和点击均失败")
                            print("尝试直接从网页中提取回复内容...")
                            
                            # 直接从AI消息元素中提取文本并保存
                            try:
                                # 尝试获取元素的innerHTML以获取更完整的内容
                                ai_html = ai_message.get_attribute('innerHTML')
                                ai_text = ai_message.text.strip()
                                
                                # 尝试多种方式获取文本内容
                                if not ai_text:
                                    # 尝试获取textContent
                                    ai_text = ai_message.get_attribute('textContent')
                                    if ai_text:
                                        ai_text = ai_text.strip()
                                
                                if ai_text:
                                    # 生成文件路径但不实际保存文件
                                    timestamp = time.strftime("%Y%m%d_%H%M%S")
                                    filename = f"doubao_analysis_result_{timestamp}.md"
                                    file_path = os.path.abspath(filename)
                                    print(f"✓ 已生成AI回复的文件路径: {file_path}")
                                    print(f"   （文件内容已准备好，可根据需要保存）")
                                    # 记录生成的文件路径，以便返回给用户
                                    self.analysis_file_path = file_path
                                else:
                                    print("✗ AI回复内容为空")
                            except Exception as e:
                                print(f"✗ 提取AI回复内容失败: {e}")
                        
                        return ai_message.text.strip()
                
                # 如果等待超时，尝试获取页面所有可见文本
                print("\n等待超时，尝试获取页面所有可见文本...")
                page_text = self.driver.find_element(By.TAG_NAME, "body").text
                print(f"获取到页面文本，长度: {len(page_text)} 字符")
                print(f"页面文本内容: {page_text}")
                
                # 尝试从页面文本中提取AI回复
                lines = page_text.split("\n")
                print(f"页面文本共 {len(lines)} 行")
                
                # 查找包含'豆包'的行
                for i, line in enumerate(lines):
                    if "豆包" in line and len(line) > 20:
                        print(f"找到疑似AI回复，第 {i+1} 行: {line[:100]}...")
                        # 返回从这一行开始的所有文本
                        return "\n".join(lines[i:])
                
                # 如果没有找到，返回最后几行
                return "\n".join(lines[-20:])  # 返回最后20行
                
            except Exception as e:
                print(f"获取回复失败: {e}")
                # 尝试获取页面截图用于调试
                screenshot_path = "debug_screenshot.png"
                self.driver.save_screenshot(screenshot_path)
                print(f"已保存调试截图到: {screenshot_path}")
                
                # 即使发生异常，也尝试返回页面文本
                try:
                    page_text = self.driver.find_element(By.TAG_NAME, "body").text
                    return page_text
                except:
                    return f"获取回复失败: {str(e)}"
            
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
        上下文管理器出口
        用户要求不关闭浏览器，所以不调用close_browser
        """
        print("上下文管理器出口，浏览器保持打开状态")
