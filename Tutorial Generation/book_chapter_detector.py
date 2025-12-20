import os
import re
import fitz
import logging
from typing import List, Dict
# 假设LLM类从llm_client.py导入
# from llm_client import LLM

# 获取logger实例
logger = logging.getLogger(__name__)


class BookChapterDetector:
    def __init__(self):
        # 初始化LLM（实际使用时取消注释）
        # self.llm = LLM("豆包")
        pass

    def _load_prompt(self, prompt_path: str) -> str:
        """从本地读取提示语文件"""
        with open(prompt_path, "r", encoding="utf-8") as f:
            return f.read()

    def extract_first_30_pages(self, book_path: str, output_path: str = "./first_30_pages.pdf") -> str:
        """提取书籍前30页"""
        doc = fitz.open(book_path)
        writer = fitz.open()
        max_pages = min(30, len(doc))
        for page_num in range(max_pages):
            writer.insert_pdf(doc, from_page=page_num)
        writer.save(output_path)
        writer.close()
        doc.close()
        logger.info(f"前30页提取完成：{output_path}")
        return output_path

    def get_chapter_format(self, first_30_pdf: str) -> Dict:
        """调用豆包获取章节格式（当前用示例数据，实际取消注释）"""
        prompt = self._load_prompt("./chapter_format_prompt.md")
        # 实际调用LLM（暂注释）
        # response = self.llm.query(prompt, files=[first_30_pdf])
        
        # 示例响应（模拟豆包返回结果）
        mock_response = """
- 第1章完整标题：第1章 随机过程基础
- 章节格式规律：阿拉伯数字+章+空格+标题
- Python正则1（完整标题匹配）：r"第[\d]+章\s+[^0-9\n]+?"
- Python正则2（前缀匹配）：r"第[\d]+章"
        """
        
        # 解析响应（添加错误处理）
        format_info = {}
        try:
            full_title_match = re.search(r"Python正则1.*：r\"(.*?)\"", mock_response)
            prefix_match = re.search(r"Python正则2.*：r\"(.*?)\"", mock_response)
            if full_title_match and prefix_match:
                format_info["full_title_re"] = full_title_match.group(1)
                format_info["prefix_re"] = prefix_match.group(1)
            else:
                # 如果解析失败，使用默认正则表达式
                format_info["full_title_re"] = r"第[\d]+章\s+[^0-9\n]+?"
                format_info["prefix_re"] = r"第[\d]+章"
        except Exception as e:
            logger.warning(f"章节格式解析失败，使用默认值：{e}")
            format_info["full_title_re"] = r"第[\d]+章\s+[^0-9\n]+?"
            format_info["prefix_re"] = r"第[\d]+章"
        logger.info("章节格式解析完成")
        return format_info

    def find_chapter_start_pages(self, book_path: str, prefix_re: str) -> List[int]:
        """找所有章节起始页"""
        doc = fitz.open(book_path)
        start_pages = []
        for page_idx in range(len(doc)):
            page_text = doc[page_idx].get_text().strip()[:100]
            if re.search(prefix_re, page_text, re.IGNORECASE):
                start_pages.append(page_idx + 1)  # 转真实页码
        doc.close()
        return sorted(list(set(start_pages)))

    def crop_chapter_starts(self, book_path: str, start_pages: List[int], output_path: str = "./chapter_starts.pdf") -> str:
        """裁剪章节起始页为汇总PDF"""
        doc = fitz.open(book_path)
        writer = fitz.open()
        
        # 检查是否有起始页
        if start_pages:
            for page_num in start_pages:
                writer.insert_pdf(doc, from_page=page_num - 1)
            writer.save(output_path)
            logger.info(f"章节起始页汇总完成：{output_path}")
        else:
            # 如果没有找到起始页，创建一个包含第一页的PDF
            writer.insert_pdf(doc, from_page=0)
            writer.save(output_path)
            logger.warning(f"未找到章节起始页，使用第一页代替：{output_path}")
        
        writer.close()
        doc.close()
        return output_path

    def detect_document_type(self, book_path: str) -> str:
        """检测文档类型（论文集或普通书籍）"""
        doc = fitz.open(book_path)
        # 检查是否有标签（书签）
        if doc.get_toc():
            # 检查是否有目录、前言、附录等特殊标签
            toc = doc.get_toc()
            for item in toc:
                level, title, page = item
                title_lower = title.lower()
                if any(keyword in title_lower for keyword in ["目录", "contents", "toc", "table of contents"]):
                    return "article_set"
                if any(keyword in title_lower for keyword in ["前言", "preface", "introduction"]):
                    return "article_set"
                if any(keyword in title_lower for keyword in ["附录", "appendix"]):
                    return "article_set"
        # 检查内容特征
        for page_idx in range(min(50, len(doc))):
            page = doc[page_idx]
            text = page.get_text()
            # 检查是否有多个标题没有前缀（如论文集的论文标题）
            if len(re.findall(r'^\s*\d+\.\s*[A-Z][^\n]+$', text, re.MULTILINE)) > 3:
                return "article_set"
            if len(re.findall(r'^\s*[A-Z][A-Z\s]+\d+$', text, re.MULTILINE)) > 3:
                return "article_set"
        doc.close()
        return "normal_book"

    def get_chapter_titles_from_toc(self, book_path: str) -> List[Dict]:
        """从PDF标签（TOC）中获取论文集的章节标题"""
        doc = fitz.open(book_path)
        toc = doc.get_toc()
        chapters = []
        start_processing = False
        end_processing = False
        chapter_num = 1
        # 找到目录和前言后的第一个章节标题
        for item in toc:
            level, title, page = item
            title_lower = title.lower()
            # 检查是否开始处理（目录或前言之后）
            if not start_processing:
                if any(keyword in title_lower for keyword in ["目录", "contents", "toc", "table of contents", "前言", "preface", "introduction"]):
                    start_processing = True
                continue
            # 检查是否结束处理（附录之前）
            if any(keyword in title_lower for keyword in ["附录", "appendix", "references", "参考文献", "索引", "index"]):
                end_processing = True
                break
            # 只处理顶级标签（level 1）
            if level == 1:
                chapters.append({
                    "start_page": page,
                    "title": title if title.strip() else f"第{chapter_num}章",
                    "chapter_num": chapter_num
                })
                chapter_num += 1
        # 如果没有找到合适的标签，使用搜索功能
        if not chapters:
            chapters = self._find_chapters_by_search(book_path)
        doc.close()
        return chapters

    def _find_chapters_by_search(self, book_path: str) -> List[Dict]:
        """使用搜索功能确定论文集的章节范围"""
        doc = fitz.open(book_path)
        chapters = []
        chapter_num = 1
        # 搜索可能的章节标题模式
        patterns = [
            r'^\s*\d+\.\s*[A-Z][^\n]+$',  # 1. Introduction
            r'^\s*[A-Z][A-Z\s]+\d+$',      # PART I
            r'^\s*Chapter\s+\d+',           # Chapter 1
            r'^\s*Section\s+\d+\.',        # Section 1.1
        ]
        found_pages = set()
        for pattern in patterns:
            for page_idx in range(len(doc)):
                page = doc[page_idx]
                text = page.get_text()
                matches = re.finditer(pattern, text, re.MULTILINE)
                for match in matches:
                    # 检查是否是附录，如果是则跳过
                    title = match.group(0)
                    title_lower = title.lower()
                    if any(keyword in title_lower for keyword in ["附录", "appendix"]):
                        logger.info(f"排除附录章节：{title}")
                        continue
                    # 只添加前20个匹配（避免过多）
                    if len(found_pages) < 20:
                        found_pages.add(page_idx + 1)
        # 排序并生成章节信息
        sorted_pages = sorted(found_pages)
        for page in sorted_pages:
            chapters.append({
                "start_page": page,
                "title": f"第{chapter_num}章",
                "chapter_num": chapter_num
            })
            chapter_num += 1
        # 如果还是没有找到，使用默认章节划分
        if not chapters:
            # 默认每50页一个章节
            for i in range(0, len(doc), 50):
                start_page = i + 1
                chapters.append({
                    "start_page": start_page,
                    "title": f"第{chapter_num}章",
                    "chapter_num": chapter_num
                })
                chapter_num += 1
        doc.close()
        return chapters

    def get_chapter_titles(self, chapter_starts_pdf: str, book_path: str = None) -> List[Dict]:
        """调用豆包批量识别章节标题（当前用示例数据，支持论文集）"""
        # 如果是论文集，从TOC获取章节标题
        if book_path:
            doc_type = self.detect_document_type(book_path)
            if doc_type == "article_set":
                return self.get_chapter_titles_from_toc(book_path)
        # 普通书籍的处理方式
        prompt = "识别附件中每个页面对应的章节标题，格式：页面N → 起始页：X → 标题：XXX。注意：请排除附录（Appendix/附录）内容。"
        # 实际调用LLM（暂注释）
        # response = self.llm.query(prompt, files=[chapter_starts_pdf])
        # 示例响应
        mock_response = """
页面1 → 起始页：4 → 标题：第1章 随机过程基础
页面2 → 起始页：25 → 标题：第2章 平稳随机过程
页面3 → 起始页：56 → 标题：第3章 马尔可夫链
        """
        # 解析响应
        chapters = []
        for line in mock_response.strip().split("\n"):
            match = re.search(r"起始页：(\d+) → 标题：(.*)", line)
            if match:
                start_page = int(match.group(1))
                title = match.group(2)
                
                # 检查是否是附录，如果是则跳过
                title_lower = title.lower()
                if any(keyword in title_lower for keyword in ["附录", "appendix"]):
                    logger.info(f"排除附录章节：{title}")
                    continue
                
                # 从标题中提取章节编号
                chapter_num = None
                # 匹配中文格式：第X章
                cn_match = re.search(r"第(\d+)章", title)
                # 匹配英文格式：Chapter X
                en_match = re.search(r"Chapter\s+(\d+)", title, re.IGNORECASE)
                # 匹配数字格式：1. Introduction
                num_match = re.search(r"^(\d+)\.", title)
                
                if cn_match:
                    chapter_num = int(cn_match.group(1))
                elif en_match:
                    chapter_num = int(en_match.group(1))
                elif num_match:
                    chapter_num = int(num_match.group(1))
                
                chapters.append({
                    "start_page": start_page,
                    "title": title,
                    "chapter_num": chapter_num
                })
        return chapters

    def get_chapter_ranges(self, chapters: List[Dict], total_pages: int) -> List[Dict]:
        """生成章节页码范围并确保章节编号与标题对应"""
        # 为没有chapter_num的章节分配编号并验证一致性
        for i in range(len(chapters)):
            # 为没有chapter_num的章节分配编号
            if "chapter_num" not in chapters[i] or chapters[i]["chapter_num"] is None:
                # 尝试从标题中提取章节编号
                title = chapters[i]["title"]
                chapter_num = None
                
                # 匹配中文格式：第X章
                cn_match = re.search(r"第(\d+)章", title)
                # 匹配英文格式：Chapter X
                en_match = re.search(r"Chapter\s+(\d+)", title, re.IGNORECASE)
                # 匹配数字格式：1. Introduction
                num_match = re.search(r"^(\d+)\.", title)
                
                if cn_match:
                    chapter_num = int(cn_match.group(1))
                elif en_match:
                    chapter_num = int(en_match.group(1))
                elif num_match:
                    chapter_num = int(num_match.group(1))
                else:
                    # 如果无法从标题提取，使用索引+1作为章节编号
                    chapter_num = i + 1
                    
                chapters[i]["chapter_num"] = chapter_num
            
            # 验证章节编号与标题是否一致
            title = chapters[i]["title"]
            current_chapter_num = chapters[i]["chapter_num"]
            
            # 检查中文格式
            cn_match = re.search(r"第(\d+)章", title)
            if cn_match and int(cn_match.group(1)) != current_chapter_num:
                logger.warning(f"章节编号不匹配：章节编号{current_chapter_num}，标题{title}")
                # 修正章节编号以匹配标题
                chapters[i]["chapter_num"] = int(cn_match.group(1))
            
            # 检查英文格式
            en_match = re.search(r"Chapter\s+(\d+)", title, re.IGNORECASE)
            if en_match and int(en_match.group(1)) != current_chapter_num:
                logger.warning(f"章节编号不匹配：章节编号{current_chapter_num}，标题{title}")
                # 修正章节编号以匹配标题
                chapters[i]["chapter_num"] = int(en_match.group(1))
            
            # 检查数字格式
            num_match = re.search(r"^(\d+)\.", title)
            if num_match and int(num_match.group(1)) != current_chapter_num:
                logger.warning(f"章节编号不匹配：章节编号{current_chapter_num}，标题{title}")
                # 修正章节编号以匹配标题
                chapters[i]["chapter_num"] = int(num_match.group(1))
        
        # 生成章节页码范围
        for i in range(len(chapters)):
            if i < len(chapters) - 1:
                chapters[i]["end_page"] = chapters[i+1]["start_page"] - 1
            else:
                chapters[i]["end_page"] = total_pages
        
        return chapters


# 测试代码
if __name__ == "__main__":
    # 测试用书籍路径
    test_book_path = "./input_pdfs/随机过程教材.pdf"
    detector = BookChapterDetector()
    
    # 步骤1：提取前30页
    first_30_pdf = detector.extract_first_30_pages(test_book_path)
    
    # 步骤2：获取章节格式
    format_info = detector.get_chapter_format(first_30_pdf)
    print("章节格式：", format_info)
    
    # 步骤3：找章节起始页
    start_pages = detector.find_chapter_start_pages(test_book_path, format_info["prefix_re"])
    print("章节起始页：", start_pages)
    
    # 步骤4：裁剪起始页汇总
    chapter_starts_pdf = detector.crop_chapter_starts(test_book_path, start_pages)
    
    # 步骤5：获取章节标题
    chapters = detector.get_chapter_titles(chapter_starts_pdf)
    print("章节标题：", chapters)
    
    # 步骤6：生成章节范围
    total_pages = fitz.open(test_book_path).len()
    chapter_ranges = detector.get_chapter_ranges(chapters, total_pages)
    print("最终章节范围：")
    for ch in chapter_ranges:
        print(f"标题：{ch['title']}，页码：{ch['start_page']}-{ch['end_page']}")