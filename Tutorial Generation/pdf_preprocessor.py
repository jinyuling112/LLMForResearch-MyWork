import os
import fitz  # PyMuPDF
import logging
from typing import List, Dict

# 获取logger实例
logger = logging.getLogger(__name__)


class PDFPreprocessor:
    def __init__(self, input_dir: str):
        self.input_dir = input_dir
        self.pdf_info_list: List[Dict] = []  # 存储PDF基础信息

    def _decrypt_pdf(self, doc: fitz.Document) -> bool:
        """解密PDF（空密码优先）"""
        if doc.needs_pass:
            if doc.authenticate(""):
                logger.info(f"解密成功：{doc.name}")
                return True
            else:
                logger.error(f"解密失败（需密码）：{doc.name}")
                return False
        return True

    def _extract_preview_text(self, doc: fitz.Document, preview_pages: int = 5) -> str:
        """提取前N页文本预览（前2000字符）"""
        preview_text = ""
        max_pages = min(preview_pages, len(doc))
        for page_num in range(max_pages):
            page = doc[page_num]
            preview_text += page.get_text().strip() + "\n"
        return preview_text[:2000]

    def process_all_pdfs(self) -> List[Dict]:
        """批量预处理所有PDF"""
        for root, _, files in os.walk(self.input_dir):
            for file in files:
                if file.lower().endswith(".pdf"):
                    pdf_path = os.path.join(root, file)
                    pdf_name = os.path.splitext(file)[0]
                    try:
                        doc = fitz.open(pdf_path)
                        if not self._decrypt_pdf(doc):
                            doc.close()
                            continue
                        # 提取基础信息
                        page_count = len(doc)
                        preview_text = self._extract_preview_text(doc)
                        self.pdf_info_list.append({
                            "path": pdf_path,
                            "name": pdf_name,
                            "page_count": page_count,
                            "preview_text": preview_text
                        })
                        logger.info(f"预处理完成：{pdf_name}（页码：{page_count}）")
                        doc.close()
                    except Exception as e:
                        logger.error(f"预处理失败：{pdf_name}，错误：{str(e)}")
                        continue
        logger.info(f"总计处理有效PDF：{len(self.pdf_info_list)}个")
        return self.pdf_info_list


# 测试代码
if __name__ == "__main__":
    INPUT_DIR = "./input_pdfs"  # 本地PDF文件夹路径
    preprocessor = PDFPreprocessor(INPUT_DIR)
    pdf_info = preprocessor.process_all_pdfs()
    # 打印前3个PDF的信息
    for info in pdf_info[:3]:
        print(f"文件名：{info['name']}，路径：{info['path']}，页码：{info['page_count']}")