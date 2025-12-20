import os
import logging
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from typing import Dict, List
# 假设LLM类从llm_client.py导入
# from llm_client import LLM

# 获取logger实例
logger = logging.getLogger(__name__)


class KnowledgeMergerAndOutlineGenerator:
    def __init__(self, merge_output: str = "./full_knowledge_list.pdf", outline_output: str = "./tutorial_outline.md"):
        self.merge_output = merge_output
        self.outline_output = outline_output
        self.styles = getSampleStyleSheet()
        # 初始化LLM（实际使用时取消注释）
        # self.llm = LLM("豆包")

    def _load_prompt(self, prompt_path: str) -> str:
        """从本地读取大纲提示语"""
        try:
            with open(prompt_path, "r", encoding="utf-8") as f:
                return f.read()
        except Exception as e:
            logger.error(f"加载提示语失败：{prompt_path}，错误：{str(e)}")
            # 返回默认提示语
            return "请根据提供的知识清单生成一份详细的教程大纲，包括总标题、章节结构、知识拓扑和偏门知识删除清单。"

    def merge_knowledge_list(self, knowledge_dict: Dict) -> None:
        """合并知识清单为PDF"""
        # 验证知识字典是否为空
        if not knowledge_dict or not isinstance(knowledge_dict, dict):
            logger.error("合并知识清单失败：知识字典为空或格式无效")
            return
        
        # 确保输出目录存在
        output_dir = os.path.dirname(self.merge_output)
        if output_dir:
            os.makedirs(output_dir, exist_ok=True)
            
        try:
            # 初始化PDF模板
            doc = SimpleDocTemplate(
                self.merge_output,
                pagesize=A4,
                rightMargin=30,
                leftMargin=30,
                topMargin=30,
                bottomMargin=20,
                encoding="utf-8"
            )
            # 定义样式
            title_style = ParagraphStyle(
                "title",
                parent=self.styles["Heading1"],
                alignment=1,  # 居中
                spaceAfter=30
            )
            content_style = ParagraphStyle(
                "content",
                parent=self.styles["BodyText"],
                fontSize=11,
                spaceAfter=10
            )
            # 构建内容
            elements = []
            elements.append(Paragraph("全量知识清单（书籍+文献）", title_style))
            elements.append(Spacer(1, 10))
            
            # 按书籍→文献顺序添加内容
            for pdf_path, content in knowledge_dict.items():
                if not pdf_path or not content:
                    logger.warning("跳过无效的知识条目：PDF路径或内容为空")
                    continue
                    
                file_name = os.path.basename(pdf_path)
                elements.append(Paragraph(f"=== {file_name} ===", self.styles["Heading2"]))
                # 安全处理内容，避免HTML注入
                safe_content = content.replace("<", "&lt;").replace(">", "&gt;").replace("\n", "<br/>")
                elements.append(Paragraph(safe_content, content_style))
                elements.append(Spacer(1, 20))
            
            # 生成PDF
            doc.build(elements)
            logger.info(f"知识清单合并完成：{self.merge_output}")
        except Exception as e:
            logger.error(f"合并知识清单失败：{str(e)}")

    def generate_tutorial_outline(self) -> str:
        """调用豆包生成教程大纲（当前用示例数据）"""
        prompt = self._load_prompt("./tutorial_outline_prompt.md")
        # 实际调用LLM（暂注释）
        # response = self.llm.query(prompt, files=[self.merge_output])
        
        # 示例响应（模拟豆包返回）
        mock_response = """
# 教程总标题：随机过程与机器学习应用进阶教程
## 第一部分 [层级：基础层] 核心数学基础
### 1.1 [重要性：核心] 随机过程基础概念
- 知识点1：随机过程的数学定义【重要性：A级｜ML关联度：高｜来源：书籍_随机过程教材_第1章随机过程基础_4-24.pdf_页码4-8】
  - 前置依赖知识点：无
  - 内容深度要求：详细解释（含定义+公式+ML应用场景）

## 知识拓扑结构
### 1. 随机过程基础
- 随机过程的数学定义 → 平稳随机过程的判定条件（依赖）

## 偏门知识删除清单
1. 知识点名称：随机过程的历史沿革
   - 删除原因：ML关联度低+非核心衔接内容
   - 来源：书籍_随机过程教材_第1章随机过程基础_4-24.pdf_页码10-12
""".strip()
        
        # 保存大纲到本地
        try:
            # 确保输出目录存在
            output_dir = os.path.dirname(self.outline_output)
            if output_dir:
                os.makedirs(output_dir, exist_ok=True)
            
            with open(self.outline_output, "w", encoding="utf-8") as f:
                f.write(mock_response)
            logger.info(f"教程大纲生成完成：{self.outline_output}")
        except Exception as e:
            logger.error(f"保存教程大纲失败：{str(e)}")
        
        return mock_response


# 测试代码
if __name__ == "__main__":
    # 模拟知识清单数据（来自阶段4的输出）
    mock_knowledge_dict = {
        "./split_pdfs/books/书籍_随机过程教材_第1章随机过程基础_4-24.pdf": "1. 知识名称: 随机过程的数学定义\n   核心定义: 设$(\Omega, \mathcal{F}, P)$为概率空间，$T$为参数集，$\{X_t(\omega)\}_{t\in T}$为随机过程。\n   数学本质: 描述随机现象随时间演化的数学模型。\n   机器学习关联点: 为时序数据建模提供基础框架。\n   来源定位: 书籍_随机过程教材_第1章随机过程基础_4-24.pdf_页码4-8"
    }
    
    # 初始化合并器
    merger = KnowledgeMergerAndOutlineGenerator()
    # 合并知识清单
    merger.merge_knowledge_list(mock_knowledge_dict)
    # 生成大纲
    outline = merger.generate_tutorial_outline()
    print("教程大纲：\n", outline)