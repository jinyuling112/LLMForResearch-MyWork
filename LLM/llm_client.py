#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LLM客户端类，支持4种调用模式：test、web、api、human
"""

import os
import json
import datetime
import shutil
import pandas as pd
import requests
from typing import List, Dict, Optional

class LLM:
    """
    LLM客户端类
    
    支持4种调用模式：
    1. test：测试模式，返回模拟数据
    2. web：Web交互模式，空壳实现
    3. api：API调用模式，空壳实现
    4. human：人工交互模式，与用户进行交互
    """
    
    # 支持的Web模式列表
    SUPPORTED_WEB_MODELS = ["web_doubao", "web_deepseek"]
    
    # 支持的API模式列表
    SUPPORTED_API_MODELS = ["api_doubao", "api_qwen", "api_deepseek", "api_kimi", "api_gemini", "api_chatgpt"]
    
    def __init__(self, model: str, method: str = "test"):
        """
        初始化LLM客户端
        
        Args:
            model: 模型名称
            method: 调用方法，可选值：test、web_xxx、api_xxx、human
        """
        self.model = model
        self.method = method
        
        # 检查方法是否支持
        self._validate_method()
        
        # 设置LLM模块根目录和Human交互目录
        self.llm_dir = os.path.dirname(os.path.abspath(__file__))
        self.human_space_dir = os.path.join(self.llm_dir, "Human Interaction Space")
        
    def _validate_method(self):
        """
        验证调用方法是否支持
        """
        if self.method == "test":
            return
        elif self.method.startswith("web_"):
            if self.method not in self.SUPPORTED_WEB_MODELS:
                raise ValueError(f"不支持的Web模型: {self.method}，支持的模型: {self.SUPPORTED_WEB_MODELS}")
        elif self.method.startswith("api_"):
            if self.method not in self.SUPPORTED_API_MODELS:
                raise ValueError(f"不支持的API模型: {self.method}，支持的模型: {self.SUPPORTED_API_MODELS}")
        elif self.method == "human":
            return
        else:
            raise ValueError(f"不支持的调用方法: {self.method}")
    
    def query(self, prompt: str, files: List[str] = None, follow_up: bool = False, deep_thinking: bool = False) -> str:
        """
        向LLM发送查询请求
        
        Args:
            prompt: 查询提示语
            files: 参考文件列表
            follow_up: 是否为追问
            deep_thinking: 是否开启深度思考
            
        Returns:
            LLM的回答
        """
        if files is None:
            files = []
        
        if self.method == "test":
            return self._test_mode(prompt)
        elif self.method.startswith("web_"):
            return self._web_mode(prompt, files, follow_up, deep_thinking)
        elif self.method.startswith("api_"):
            return self._api_mode(prompt, files, follow_up, deep_thinking)
        elif self.method == "human":
            return self._human_mode(prompt, files, follow_up, deep_thinking)
        else:
            raise ValueError(f"不支持的调用方法: {self.method}")
    
    def _test_mode(self, prompt: str) -> str:
        """
        测试模式，返回模拟数据
        """
        print("当前使用test模式，返回模拟数据...")
        return "# 模拟回答\n\n这是测试模式下的模拟回答。\n\n## 数学公式示例\n$$\\int_{-\\infty}^{\\infty} e^{-x^2} dx = \\sqrt{\\pi}$$\n\n## 表格示例\n| 列1 | 列2 |\n|-----|-----|\n| 行1 | 行1 |\n| 行2 | 行2 |"
    
    def _web_mode(self, prompt: str, files: List[str], follow_up: bool, deep_thinking: bool) -> str:
        """
        Web模式，使用Selenium自动驱动浏览器
        """
        from .web_selenium import WebSeleniumClient
        
        print(f"当前使用web模式，模型: {self.method}")
        print(f"提示语: {prompt[:100]}...")
        print(f"参考文件: {len(files)}个")
        print(f"是否追问: {follow_up}")
        print(f"是否深度思考: {deep_thinking}")
        
        try:
            # 提取模型名称（如"web_doubao" -> "doubao"）
            model_name = self.method.replace("web_", "")
            
            # 创建WebSeleniumClient实例
            client = WebSeleniumClient(model=model_name, headless=False)
            
            # 启动浏览器
            client.start_browser()
            
            # 登录（如果需要）
            if model_name == "doubao":
                client.login_doubao()
            
            # 发送消息
            client.send_message(prompt)
            
            # 获取回复
            response = client.get_response()
            
            # 关闭浏览器
            client.close_browser()
            
            return response
        except Exception as e:
            print(f"Web模式调用出错: {e}")
            return f"# Web模式错误\n\n调用{self.method}时发生错误: {str(e)}"
    
    def _api_mode(self, prompt: str, files: List[str], follow_up: bool, deep_thinking: bool) -> str:
        """
        API模式，根据不同的API模型调用相应的接口
        """
        print(f"当前使用api模式，模型: {self.method}")
        print(f"提示语: {prompt[:100]}...")
        print(f"参考文件: {len(files)}个")
        print(f"是否追问: {follow_up}")
        print(f"是否深度思考: {deep_thinking}")
        
        # 根据不同的API模型调用相应的函数
        api_model = self.method.replace("api_", "")
        try:
            if api_model == "doubao":
                return self._call_doubao_api(prompt)
            elif api_model == "qwen":
                return self._call_qwen_api(prompt)
            elif api_model == "deepseek":
                return self._call_deepseek_api(prompt)
            elif api_model == "kimi":
                return self._call_kimi_api(prompt)
            elif api_model == "gemini":
                return self._call_gemini_api(prompt)
            elif api_model == "chatgpt":
                return self._call_chatgpt_api(prompt)
            else:
                raise ValueError(f"不支持的API模型: {api_model}")
        except Exception as e:
            print(f"API调用出错: {e}")
            return f"# API调用错误\n\n调用{api_model}时发生错误: {str(e)}"
    
    def _human_mode(self, prompt: str, files: List[str], follow_up: bool, deep_thinking: bool) -> str:
        """
        人工交互模式，与用户进行交互
        """
        # 创建交互子文件夹
        interaction_time = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        interaction_dir = os.path.join(self.human_space_dir, interaction_time)
        os.makedirs(interaction_dir, exist_ok=True)
        
        # 创建files子文件夹
        files_dir = os.path.join(interaction_dir, "files")
        os.makedirs(files_dir, exist_ok=True)
        
        # 保存提示语
        prompt_file = os.path.join(interaction_dir, "提示语.md")
        with open(prompt_file, "w", encoding="utf-8") as f:
            f.write(prompt)
        
        # 保存询问模式信息
        query_mode = {
            "is_follow_up": follow_up,
            "is_deep_thinking": deep_thinking,
            "timestamp": datetime.datetime.now().isoformat()
        }
        query_mode_file = os.path.join(interaction_dir, "询问模式.json")
        with open(query_mode_file, "w", encoding="utf-8") as f:
            json.dump(query_mode, f, ensure_ascii=False, indent=2)
        
        # 复制参考文件到files目录
        file_info_list = []
        for i, file_path in enumerate(files):
            if os.path.exists(file_path):
                # 获取文件名
                file_name = os.path.basename(file_path)
                # 复制文件
                dest_path = os.path.join(files_dir, file_name)
                shutil.copy2(file_path, dest_path)
                
                # 获取文件信息
                file_size = os.path.getsize(dest_path)
                
                # 创建文件信息记录
                file_info = {
                    "文件编号": i + 1,
                    "原始文件名": file_name,
                    "复制后路径": dest_path,
                    "文件大小(字节)": file_size,
                    "文件类型": os.path.splitext(file_name)[1],
                    "来自章节": "",
                    "章节页码范围": "",
                    "章节页数": "",
                    "上传时间": datetime.datetime.now().isoformat()
                }
                file_info_list.append(file_info)
        
        # 保存文件信息到Excel
        if file_info_list:
            df = pd.DataFrame(file_info_list)
            excel_file = os.path.join(interaction_dir, "file_info.xlsx")
            df.to_excel(excel_file, index=False)
        
        # 与用户交互
        print("\n" + "=" * 80)
        print("当前使用human模式，请按照以下步骤操作:")
        print("=" * 80)
        print(f"1. 所有交互材料位于目录: {interaction_dir}")
        print("2. 操作指南:")
        print(f"   - 提示语文件: {prompt_file}")
        print(f"   - 参考文件目录: {files_dir}")
        print(f"   - 询问模式信息: {query_mode_file}")
        print(f"   - 文件信息表格: {os.path.join(interaction_dir, 'file_info.xlsx')}")
        print(f"   - 是否为追问: {'是' if follow_up else '否'}")
        print(f"   - 是否开启深度思考: {'是' if deep_thinking else '否'}")
        print("3. 请手动调用外部LLM工具(如豆包、DeepSeek等):")
        print("   - 复制提示语内容到LLM工具")
        print("   - 上传参考文件(如有)")
        print("   - 执行LLM查询")
        print("4. 保存LLM回答:")
        print("   - 将LLM生成的回答保存为Markdown格式")
        print("   - 确保包含所有公式、表格和格式")
        print(f"   - 命名为: 回答.md")
        print(f"   - 保存到目录: {interaction_dir}")
        print("5. 完成后，请在此输入任意非空字符串并按回车继续...")
        print("=" * 80)
        
        # 等待用户输入
        user_input = input("请输入任意非空字符串并按回车: ").strip()
        
        # 读取回答文件
        answer_file = os.path.join(interaction_dir, "回答.md")
        if not os.path.exists(answer_file):
            raise FileNotFoundError(f"未找到回答文件: {answer_file}")
        
        with open(answer_file, "r", encoding="utf-8") as f:
            answer = f.read()
        
        return answer
    
    def _call_doubao_api(self, prompt: str) -> str:
        """
        调用豆包API
        """
        api_key = os.environ.get("DOUBAO_API_KEY")
        if not api_key:
            raise ValueError("未设置DOUBAO_API_KEY环境变量")
        
        url = "https://api.doubao.com/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        data = {
            "model": "doubao-pro",
            "messages": [
                {"role": "user", "content": prompt}
            ]
        }
        
        response = requests.post(url, headers=headers, json=data)
        response.raise_for_status()
        result = response.json()
        return result["choices"][0]["message"]["content"]
    
    def _call_qwen_api(self, prompt: str) -> str:
        """
        调用通义千问API
        """
        api_key = os.environ.get("QWEN_API_KEY")
        if not api_key:
            raise ValueError("未设置QWEN_API_KEY环境变量")
        
        url = "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        data = {
            "model": "qwen-turbo",
            "input": {
                "messages": [
                    {"role": "user", "content": prompt}
                ]
            }
        }
        
        response = requests.post(url, headers=headers, json=data)
        response.raise_for_status()
        result = response.json()
        return result["output"]["text"]
    
    def _call_deepseek_api(self, prompt: str) -> str:
        """
        调用深度求索API
        """
        api_key = os.environ.get("DEEPSEEK_API_KEY")
        if not api_key:
            raise ValueError("未设置DEEPSEEK_API_KEY环境变量")
        
        url = "https://api.deepseek.com/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        data = {
            "model": "deepseek-chat",
            "messages": [
                {"role": "user", "content": prompt}
            ]
        }
        
        response = requests.post(url, headers=headers, json=data)
        response.raise_for_status()
        result = response.json()
        return result["choices"][0]["message"]["content"]
    
    def _call_kimi_api(self, prompt: str) -> str:
        """
        调用智谱清言API
        """
        api_key = os.environ.get("KIMI_API_KEY")
        if not api_key:
            raise ValueError("未设置KIMI_API_KEY环境变量")
        
        url = "https://api.moonshot.cn/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        data = {
            "model": "moonshot-v1-8k",
            "messages": [
                {"role": "user", "content": prompt}
            ]
        }
        
        response = requests.post(url, headers=headers, json=data)
        response.raise_for_status()
        result = response.json()
        return result["choices"][0]["message"]["content"]
    
    def _call_gemini_api(self, prompt: str) -> str:
        """
        调用Google Gemini API
        """
        api_key = os.environ.get("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("未设置GEMINI_API_KEY环境变量")
        
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent?key={api_key}"
        headers = {
            "Content-Type": "application/json"
        }
        data = {
            "contents": [
                {
                    "parts": [
                        {"text": prompt}
                    ]
                }
            ]
        }
        
        response = requests.post(url, headers=headers, json=data)
        response.raise_for_status()
        result = response.json()
        return result["candidates"][0]["content"]["parts"][0]["text"]
    
    def _call_chatgpt_api(self, prompt: str) -> str:
        """
        调用OpenAI ChatGPT API
        """
        api_key = os.environ.get("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("未设置OPENAI_API_KEY环境变量")
        
        url = "https://api.openai.com/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        data = {
            "model": "gpt-3.5-turbo",
            "messages": [
                {"role": "user", "content": prompt}
            ]
        }
        
        response = requests.post(url, headers=headers, json=data)
        response.raise_for_status()
        result = response.json()
        return result["choices"][0]["message"]["content"]