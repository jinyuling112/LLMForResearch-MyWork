# llm_client.py（示例骨架，需对接豆包API）
class LLM:
    def __init__(self, model_name: str):
        self.model_name = model_name
        # 初始化API密钥/客户端（根据豆包API文档）
        self.api_key = "你的豆包API密钥"
        self.api_url = "https://open.doubao.com/api/v1/chat/completions"

    def query(self, prompt: str, files: List[str] = None) -> str:
        """
        调用豆包API
        :param prompt: 提示语
        :param files: 附件文件路径列表
        :return: 豆包返回的Markdown内容
        """
        # 1. 上传文件（若有），获取file_ids
        file_ids = []
        if files:
            for file in files:
                file_id = self._upload_file(file)
                file_ids.append(file_id)
        # 2. 构造请求体
        import requests
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        data = {
            "model": "doubao-pro",
            "messages": [{"role": "user", "content": prompt, "file_ids": file_ids}],
            "temperature": 0.3,
            "max_tokens": 3000
        }
        # 3. 发送请求
        response = requests.post(self.api_url, headers=headers, json=data)
        response.raise_for_status()
        # 4. 解析响应
        return response.json()["choices"][0]["message"]["content"]

    def _upload_file(self, file_path: str) -> str:
        """上传文件到豆包，返回file_id"""
        import requests
        upload_url = "https://open.doubao.com/api/v1/files/upload"
        headers = {"Authorization": f"Bearer {self.api_key}"}
        files = {"file": open(file_path, "rb")}
        response = requests.post(upload_url, headers=headers, files=files)
        response.raise_for_status()
        return response.json()["data"]["file_id"]