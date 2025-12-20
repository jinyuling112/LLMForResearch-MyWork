import os
import re
import fitz
import logging
from PyPDF2 import PdfReader, PdfWriter
from typing import List, Dict
# 假设LLM类从llm_client.py导入
# from llm_client import LLM

# 获取logger实例
logger = logging.getLogger(__name__)


class PDFSplitterAndKnowledgeGenerator:
    def __init__(self, output_dir: str = "./split_pdfs"):
        self.output_dir = output_dir
        self.book_split_dir = os.path.join(output_dir, "books")
        self.article_split_dir = os.path.join(output_dir, "articles")
        os.makedirs(self.book_split_dir, exist_ok=True)
        os.makedirs(self.article_split_dir, exist_ok=True)
        # 初始化LLM（实际使用时取消注释）
        # self.llm = LLM("豆包")

    def _load_prompt(self, prompt_path: str) -> str:
        """从本地读取知识清单提示语"""
        try:
            with open(prompt_path, "r", encoding="utf-8") as f:
                return f.read()
        except Exception as e:
            logger.error(f"加载提示语失败：{prompt_path}，错误：{str(e)}")
            # 返回默认提示语
            return "请为以下PDF内容生成一份详细的知识清单，包括知识名称、核心定义、数学本质、机器学习关联点和来源定位。"

    def split_book_chapter(self, chapter_info: Dict) -> str:
        """按章节拆分书籍PDF"""
        # 验证必要字段是否存在
        required_fields = ["book_name", "title", "start_page", "end_page", "pdf_path"]
        for field in required_fields:
            if field not in chapter_info:
                logger.error(f"拆章失败：缺少必要字段 {field}")
                return ""

        book_name = chapter_info["book_name"]
        chapter_title = chapter_info["title"]
        start_page = chapter_info["start_page"] - 1  # PyPDF2索引从0开始
        end_page = chapter_info["end_page"] - 1
        input_path = chapter_info["pdf_path"]

        # 验证页码范围是否有效
        if start_page < 0 or end_page < start_page:
            logger.error(f"拆章失败：无效的页码范围 {chapter_info['start_page']}-{chapter_info['end_page']}")
            return ""

        # 规范文件名（过滤非法字符）
        valid_title = re.sub(r'[\\/:*?"<>|]', "_", chapter_title[:20])
        output_name = f"书籍_{book_name}_{valid_title}_{start_page+1}-{end_page+1}.pdf"
        output_path = os.path.join(self.book_split_dir, output_name)

        # 拆分PDF
        try:
            reader = PdfReader(input_path)
            # 验证页码是否在PDF总页数范围内
            if end_page >= len(reader.pages):
                logger.error(f"拆章失败：页码超出PDF总页数，PDF总页数：{len(reader.pages)}")
                return ""

            writer = PdfWriter()
            for page_num in range(start_page, end_page + 1):
                writer.add_page(reader.pages[page_num])
            with open(output_path, "wb") as f:
                writer.write(f)
            logger.info(f"拆章完成：{output_name}")
            return output_path
        except Exception as e:
            logger.error(f"拆章失败：{chapter_title}，错误：{str(e)}")
            return ""

    def generate_knowledge_list(self, pdf_path: str) -> str:
        """调用豆包生成知识清单（当前用示例数据）"""
        # 使用相对于脚本的路径加载提示语
        script_dir = os.path.dirname(os.path.abspath(__file__))
        prompt_path = os.path.join(script_dir, "knowledge_list_prompt.md")
        
        try:
            prompt = self._load_prompt(prompt_path)
            # 实际调用LLM（暂注释）
            # response = self.llm.query(prompt, files=[pdf_path])
            
            # 示例响应（模拟豆包返回）
            mock_response = r"""
1. 知识名称：随机过程的数学定义
   核心定义：设$(\Omega, \mathcal{F}, P)$为概率空间，$T$为参数集，${X_t(\omega)}_{t\in T}$为随机过程。
   数学本质：描述随机现象随时间演化的数学模型。
   机器学习关联点：为时序数据建模提供基础框架。
   来源定位：书籍_随机过程教材_第1章随机过程基础_4-24.pdf_页码4-8
            """.strip()
            return mock_response
        except Exception as e:
            logger.error(f"生成知识清单失败：{pdf_path}，错误：{str(e)}")
            return ""

    def batch_process(self, chapter_ranges: List[Dict], article_paths: List[str]) -> Dict:
        """批量拆章+生成知识清单"""
        knowledge_dict = {}
        
        # 处理书籍章节
        for chapter in chapter_ranges:
            # 使用原始的book_name，不覆盖
            split_path = self.split_book_chapter(chapter)
            if split_path:
                knowledge = self.generate_knowledge_list(split_path)
                if knowledge:  # 确保知识清单不为空
                    knowledge_dict[split_path] = knowledge
        
        # 处理文献（无需拆分，直接生成知识清单）
        for article_path in article_paths:
            knowledge = self.generate_knowledge_list(article_path)
            if knowledge:  # 确保知识清单不为空
                knowledge_dict[article_path] = knowledge
        
        logger.info(f"批量生成完成，共生成{len(knowledge_dict)}份知识清单")
        return knowledge_dict


# 测试代码
if __name__ == "__main__":
    # 模拟章节范围数据（来自阶段3的输出）
    mock_chapter_ranges = [
        {
            "title": "第1章 随机过程基础",
            "start_page": 4,
            "end_page": 24,
            "pdf_path": "./input_pdfs/随机过程教材.pdf"
        }
    ]
    # 模拟文献路径
    mock_article_paths = ["./input_pdfs/扩散模型论文.pdf"]
    
    # 初始化处理器
    processor = PDFSplitterAndKnowledgeGenerator()
    # 批量处理
    knowledge_dict = processor.batch_process(mock_chapter_ranges, mock_article_paths)
    
    # 打印结果
    print("知识清单生成结果：")
    for pdf_path, content in knowledge_dict.items():
        print(f"文件：{os.path.basename(pdf_path)}")
        print(f"内容：\n{content}\n")