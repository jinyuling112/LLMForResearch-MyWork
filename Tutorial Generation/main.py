import os
import logging
import pandas as pd
from typing import List, Dict

# 导入各阶段模块（确保所有py文件在同一目录）
from pdf_preprocessor import PDFPreprocessor
from pdf_type_classifier import PDFTypeClassifier
from book_chapter_detector import BookChapterDetector
from pdf_splitter_and_knowledge_generator import PDFSplitterAndKnowledgeGenerator
from knowledge_merger_and_outline import KnowledgeMergerAndOutlineGenerator
# 延迟导入，避免启动时因WeasyPrint依赖失败
try:
    from tutorial_content_generator import TutorialContentGenerator
    TUTORIAL_CONTENT_GENERATOR_AVAILABLE = True
except ImportError as e:
    print(f"警告：无法导入TutorialContentGenerator模块：{e}")
    print("这是由于缺少WeasyPrint依赖导致的，前两个阶段（预处理+分类+Excel生成）仍然可用")
    TUTORIAL_CONTENT_GENERATOR_AVAILABLE = False

# 全局Logger配置（统一编码+格式）
import sys
# 设置stdout编码为utf-8以解决控制台乱码
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
else:
    # Python 3.6及以下版本的兼容处理
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# 先移除所有现有的处理器，避免重复
for handler in logging.getLogger().handlers[:]:
    logging.getLogger().removeHandler(handler)

# 配置日志
# 确保日志文件使用utf-8编码
file_handler = logging.FileHandler("full_pipeline.log", encoding="utf-8")
file_handler.setFormatter(logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s"))

# 确保控制台输出正确
stream_handler = logging.StreamHandler(stream=sys.stdout)
stream_handler.setFormatter(logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s"))

# 获取根logger并配置
root_logger = logging.getLogger()
root_logger.setLevel(logging.INFO)
root_logger.addHandler(file_handler)
root_logger.addHandler(stream_handler)
logger = logging.getLogger("BookToTutorialPipeline")


class BookToTutorialPipeline:
    """书籍转教程全流程自动化管道"""
    def __init__(self, input_dir: str = "./input_pdfs", output_root: str = "./output_tutorial"):
        # 路径配置（统一管理输入/输出）
        self.input_dir = input_dir
        self.output_root = output_root
        self.split_dir = os.path.join(output_root, "split_pdfs")
        self.content_dir = os.path.join(output_root, "generated_content")
        
        # 初始化各阶段子模块
        self.preprocessor = PDFPreprocessor(input_dir)
        self.classifier = PDFTypeClassifier()
        self.chapter_detector = BookChapterDetector()
        self.splitter_generator = PDFSplitterAndKnowledgeGenerator(self.split_dir)
        self.merger_outliner = KnowledgeMergerAndOutlineGenerator(
            merge_output=os.path.join(output_root, "full_knowledge_list.pdf"),
            outline_output=os.path.join(output_root, "tutorial_outline.md")
        )
        
        # 条件初始化content_generator（仅当WeasyPrint可用时）
        if TUTORIAL_CONTENT_GENERATOR_AVAILABLE:
            self.content_generator = TutorialContentGenerator(
                content_dir=self.content_dir,
                final_pdf=os.path.join(output_root, "final_tutorial.pdf")
            )
        else:
            self.content_generator = None
        
        # 流程中间结果存储
        self.pdf_info_list: List[Dict] = []  # 阶段1输出
        self.classified_pdf_list: List[Dict] = []  # 阶段2输出
        self.book_chapter_ranges: List[Dict] = []  # 阶段3输出
        self.article_paths: List[str] = []  # 阶段2识别的文献路径
        self.knowledge_dict: Dict = {}  # 阶段4输出
        self.final_tutorial_pdf: str = ""  # 最终输出

    def step1_pdf_preprocess(self) -> None:
        """阶段1：PDF预处理（解密+基础信息提取）"""
        logger.info("===== 开始阶段1：PDF预处理 =====")
        self.pdf_info_list = self.preprocessor.process_all_pdfs()
        if not self.pdf_info_list:
            raise ValueError("阶段1失败：未找到有效PDF文件，请检查input_dir路径")
        logger.info(f"阶段1完成：共处理{len(self.pdf_info_list)}个PDF文件")

    def step2_pdf_classify(self) -> None:
        """阶段2：PDF类型判别（书籍/文献/未知）"""
        logger.info("===== 开始阶段2：PDF类型判别 =====")
        self.classified_pdf_list = self.classifier.batch_classify(self.pdf_info_list)
        
        # 为每个PDF添加编号，用于与章节信息绑定
        for idx, pdf_info in enumerate(self.classified_pdf_list, 1):
            pdf_info["pdf_id"] = idx  # 添加原始PDF编号
        
        # 分离书籍和文献（改为基于book-like字段）
        self.book_chapter_ranges = [x for x in self.classified_pdf_list if x.get("is_book_like", False)]
        self.article_paths = [x["path"] for x in self.classified_pdf_list if not x.get("is_book_like", False)]
        logger.info(f"阶段2完成：识别出{len(self.book_chapter_ranges)}本书籍，{len(self.article_paths)}篇文献")
        # 生成PDF分类结果Excel表格
        self.generate_classification_excel()
        
    def generate_classification_excel(self) -> None:
        """生成PDF分类结果Excel表格"""
        logger.info("===== 开始生成PDF分类结果Excel表格 =====")
        
        # 准备Excel数据
        excel_data = []
        for idx, pdf_info in enumerate(self.classified_pdf_list, 1):
            excel_data.append({
                "编号": idx,
                "标题": pdf_info["name"],
                "类型": pdf_info["type"],
                "置信度": pdf_info["confidence"],
                "页码": pdf_info["page_count"],
                "文件路径": pdf_info["path"],
                "book-like": pdf_info.get("is_book_like", False)
            })
        
        # 创建DataFrame
        df = pd.DataFrame(excel_data)
        
        # 设计Excel文件路径
        excel_path = os.path.join(self.output_root, "pdf_classification_result.xlsx")
        
        # 生成Excel文件
        try:
            df.to_excel(excel_path, index=False, engine="openpyxl")
            logger.info(f"PDF分类结果Excel已生成：{excel_path}")
        except Exception as e:
            logger.error(f"生成Excel失败：{str(e)}", exc_info=True)
            raise

    def step3_chapter_detect(self) -> None:
        """阶段3：书籍章节识别（批量处理所有book-like PDF）"""
        logger.info("===== 开始阶段3：书籍章节识别 =====")
        if not self.book_chapter_ranges:
            raise ValueError("阶段3失败：未识别到书籍类型PDF")
        
        # 批量处理所有book-like PDF
        all_chapters = []
        for book_idx, book_info in enumerate(self.book_chapter_ranges):
            book_path = book_info["path"]
            book_name = book_info["name"]
            total_pages = book_info["page_count"]
            pdf_id = book_info["pdf_id"]  # 原始PDF编号
            
            logger.info(f"开始处理第{book_idx + 1}本书籍：{book_name}")
            
            # 检测文档类型
            doc_type = self.chapter_detector.detect_document_type(book_path)
            if doc_type == "article_set":
                # 论文集：直接从TOC获取章节
                chapters = self.chapter_detector.get_chapter_titles_from_toc(book_path)
            else:
                # 普通书籍：使用传统章节检测流程
                # 提取前30页
                first_30_pdf = self.chapter_detector.extract_first_30_pages(book_path)
                # 获取章节格式
                format_info = self.chapter_detector.get_chapter_format(first_30_pdf)
                # 找章节起始页
                start_pages = self.chapter_detector.find_chapter_start_pages(book_path, format_info["prefix_re"])
                # 裁剪起始页汇总
                chapter_starts_pdf = self.chapter_detector.crop_chapter_starts(book_path, start_pages)
                # 获取章节标题
                chapters = self.chapter_detector.get_chapter_titles(chapter_starts_pdf, book_path)
            
            # 生成章节范围
            chapters_with_ranges = self.chapter_detector.get_chapter_ranges(chapters, total_pages)
            
            # 补充书籍基础信息
            for chapter in chapters_with_ranges:
                chapter["book_name"] = book_name
                chapter["pdf_path"] = book_path
                chapter["original_pdf_id"] = pdf_id  # 绑定原始PDF编号
                
            all_chapters.extend(chapters_with_ranges)
            logger.info(f"书籍{book_name}处理完成：识别出{len(chapters_with_ranges)}个章节")
        
        # 更新章节信息
        self.book_chapter_ranges = all_chapters
        logger.info(f"阶段3完成：共处理{len(self.book_chapter_ranges)}个章节，页码范围已生成")
        
        # 生成章节信息Excel
        self.generate_chapter_excel()

    def generate_chapter_excel(self) -> None:
        """生成章节信息Excel文件"""
        logger.info("===== 开始生成章节信息Excel文件 =====")
        
        # 准备Excel数据
        excel_data = []
        for idx, chapter in enumerate(self.book_chapter_ranges, 1):
            # 构建页码范围字符串
            page_range = f"{chapter['start_page']}-{chapter['end_page']}"
            
            # 计算章节对应的页数
            chapter_pages = chapter['end_page'] - chapter['start_page'] + 1
            
            # 确保章节序号存在
            chapter_num = chapter.get('chapter_num', idx)  # 如果没有chapter_num，使用章节在总列表中的序号
            
            # 确保章节标题存在
            chapter_title = chapter.get('title', f"第{chapter_num}章")  # 如果没有标题，使用默认标题
            
            # 准备数据行
            excel_data.append({
                "编号": idx,
                "book-like的原始pdf编号": chapter.get('original_pdf_id', ''),
                "章节序号": chapter_num,
                "页码范围": page_range,
                "章节对应的页数": chapter_pages,
                "章节标题": chapter_title,
                "原始pdf的标题": chapter.get('book_name', '')  # 添加原始PDF标题字段
            })
        
        # 创建DataFrame
        df = pd.DataFrame(excel_data)
        
        # 设计Excel文件路径
        excel_path = os.path.join(self.output_root, "chapter_information.xlsx")
        
        # 生成Excel文件
        try:
            df.to_excel(excel_path, index=False, engine="openpyxl")
            logger.info(f"章节信息Excel已生成：{excel_path}")
        except Exception as e:
            logger.error(f"生成章节信息Excel失败：{str(e)}", exc_info=True)
            raise
    
    def generate_materials_excel(self) -> None:
        """生成输入材料清单Excel文件"""
        logger.info("===== 开始生成输入材料清单Excel文件 =====")
        
        # 准备Excel数据
        excel_data = []
        
        # 获取所有用于生成教程的PDF文件路径
        tutorial_pdf_files = list(self.knowledge_dict.keys())
        
        # 遍历所有分类后的PDF文件
        for idx, classified_pdf in enumerate(self.classified_pdf_list, 1):
            # 获取PDF的基本信息
            pdf_path = classified_pdf["path"]
            pdf_name = classified_pdf["name"]
            pdf_type = classified_pdf["type"]
            is_book_like = classified_pdf.get("is_book_like", False)
            page_count = classified_pdf["page_count"]
            
            # 检查是否用于生成教程
            used_in_tutorial = "是" if any(pdf_path in tutorial_pdf for tutorial_pdf in tutorial_pdf_files) else "否"
            
            # 获取章节范围信息（如果是book-like）
            chapter_info = ""
            if is_book_like:
                chapters = [ch for ch in self.book_chapter_ranges if ch.get("pdf_path") == pdf_path]
                if chapters:
                    chapter_ranges = []
                    for ch in chapters:
                        chapter_ranges.append(f"第{ch.get('chapter_num', '')}章: {ch.get('start_page', '')}-{ch.get('end_page', '')}")
                    chapter_info = "\n".join(chapter_ranges)
            
            # 准备数据行
            excel_data.append({
                "材料ID": idx,
                "文件名": pdf_name,
                "文件路径": pdf_path,
                "类型": pdf_type,
                "总页码": page_count,
                "是否为book-like": "是" if is_book_like else "否",
                "章节范围（如适用）": chapter_info,
                "是否用于教程生成": used_in_tutorial
            })
        
        # 创建DataFrame
        df = pd.DataFrame(excel_data)
        
        # 获取最终教程PDF所在目录
        if self.final_tutorial_pdf:
            excel_dir = os.path.dirname(self.final_tutorial_pdf)
        else:
            excel_dir = self.output_root
        
        # 设计Excel文件路径
        excel_path = os.path.join(excel_dir, "input_materials_list.xlsx")
        
        # 生成Excel文件
        try:
            df.to_excel(excel_path, index=False, engine="openpyxl")
            logger.info(f"输入材料清单Excel已生成：{excel_path}")
        except Exception as e:
            logger.error(f"生成输入材料清单Excel失败：{str(e)}", exc_info=True)
            raise

    def step4_split_and_knowledge(self) -> None:
        """阶段4：拆章+知识清单生成"""
        logger.info("===== 开始阶段4：拆章+知识清单生成 =====")
        self.knowledge_dict = self.splitter_generator.batch_process(self.book_chapter_ranges, self.article_paths)
        logger.info(f"阶段4完成：生成{len(self.knowledge_dict)}份知识清单")

    def step5_merge_and_outline(self) -> None:
        """阶段5：知识清单合并+教程大纲生成"""
        logger.info("===== 开始阶段5：知识清单合并+大纲生成 =====")
        # 合并知识清单为PDF
        self.merger_outliner.merge_knowledge_list(self.knowledge_dict)
        # 生成教程大纲
        self.merger_outliner.generate_tutorial_outline()
        logger.info("阶段5完成：知识清单合并PDF+教程大纲已生成")

    def step6_generate_tutorial(self) -> None:
        """阶段6：分块生成教程内容+最终PDF"""
        logger.info("===== 开始阶段6：教程内容生成+最终PDF =====")
        outline_path = self.merger_outliner.outline_output
        
        # 获取所有生成知识清单的PDF文件路径
        pdf_files = list(self.knowledge_dict.keys())
        logger.info(f"获取到{len(pdf_files)}个相关PDF文件用于教程内容生成")
        
        # 调用batch_generate方法，传递PDF文件路径
        self.final_tutorial_pdf = self.content_generator.batch_generate(outline_path, pdf_files=pdf_files)
        logger.info(f"阶段6完成：最终教程PDF已生成，路径：{self.final_tutorial_pdf}")
        
        # 生成输入材料清单Excel
        self.generate_materials_excel()

    def run_pipeline(self) -> str:
        """执行全流程（按固定顺序）"""
        try:
            # 创建输出根目录
            os.makedirs(self.output_root, exist_ok=True)
            
            # 按顺序执行各阶段
            self.step1_pdf_preprocess()
            self.step2_pdf_classify()
            self.step3_chapter_detect()
            self.step4_split_and_knowledge()
            self.step5_merge_and_outline()
            
            # 仅当content_generator可用时执行阶段6
            if self.content_generator is not None:
                self.step6_generate_tutorial()
                logger.info("===== 全流程执行完成 =====")
                return self.final_tutorial_pdf
            else:
                logger.info("===== 前5个阶段执行完成 =====")
                logger.info("阶段6（教程内容生成）因缺少WeasyPrint依赖而跳过")
                return ""
        except Exception as e:
            logger.error(f"全流程执行失败：{str(e)}", exc_info=True)
            raise


if __name__ == "__main__":
    """测试全流程（使用模拟数据+本地文件，无需实际LLM调用）"""
    # 1. 配置测试路径（确保input_pdfs目录下有测试PDF，或用模拟数据）
    TEST_INPUT_DIR = "./input_pdfs"
    TEST_OUTPUT_DIR = "./output_tutorial"
    
    print("=== PDF转教程流水线测试 ===")
    print("1. 仅测试前2个阶段（预处理+分类+Excel生成）")
    # 根据WeasyPrint可用性决定是否显示完整流程选项
    if TUTORIAL_CONTENT_GENERATOR_AVAILABLE:
        print("2. 测试完整流程")
        # 强制选择模式2，测试完整流程
        choice = "2"
        print(f"自动选择测试模式：{choice}")
    else:
        print("2. 测试完整流程（不可用：缺少WeasyPrint依赖）")
        # 即使缺少WeasyPrint，也测试前3个阶段（预处理+分类+章节检测+Excel生成）
        print("3. 测试前3个阶段（预处理+分类+章节检测+Excel生成）")
        choice = "3"  # 选择模式3
        print(f"自动选择测试模式：{choice}")
    
    # 2. 初始化并运行全流程管道
    pipeline = BookToTutorialPipeline(
        input_dir=TEST_INPUT_DIR,
        output_root=TEST_OUTPUT_DIR
    )
    
    # 3. 根据选择执行相应的测试
    try:
        if choice == "1":
            # 仅执行前两个阶段
            pipeline.step1_pdf_preprocess()
            pipeline.step2_pdf_classify()
            print(f"\n测试完成！前2个阶段执行成功。")
            print(f"输出文件目录：{TEST_OUTPUT_DIR}")
            print("关键输出文件：")
            print(f"- PDF分类结果Excel：{os.path.join(TEST_OUTPUT_DIR, 'pdf_classification_result.xlsx')}")
        elif choice == "2":
            # 执行全流程
            final_pdf_path = pipeline.run_pipeline()
            print(f"\n测试完成！最终教程PDF路径：{final_pdf_path}")
            print(f"输出文件目录：{TEST_OUTPUT_DIR}")
            print("关键输出文件：")
            print(f"- 全量知识清单：{os.path.join(TEST_OUTPUT_DIR, 'full_knowledge_list.pdf')}")
            print(f"- 教程大纲：{os.path.join(TEST_OUTPUT_DIR, 'tutorial_outline.md')}")
            print(f"- 最终教程PDF：{final_pdf_path}")
            print(f"- 章节信息Excel：{os.path.join(TEST_OUTPUT_DIR, 'chapter_information.xlsx')}")
        elif choice == "3":
            # 执行前3个阶段（预处理+分类+章节检测+Excel生成）
            pipeline.step1_pdf_preprocess()
            pipeline.step2_pdf_classify()
            pipeline.step3_chapter_detect()
            print(f"\n测试完成！前3个阶段执行成功。")
            print(f"输出文件目录：{TEST_OUTPUT_DIR}")
            print("关键输出文件：")
            print(f"- PDF分类结果Excel：{os.path.join(TEST_OUTPUT_DIR, 'pdf_classification_result.xlsx')}")
            print(f"- 章节信息Excel：{os.path.join(TEST_OUTPUT_DIR, 'chapter_information.xlsx')}")
    except Exception as e:
        print(f"\n测试过程中出现错误：{str(e)}")
        import traceback
        traceback.print_exc()
        print("请检查：")
        print("1. input_pdfs目录是否存在有效PDF文件；")
        print("2. 所有依赖包是否安装（pymupdf/PyPDF2/reportlab/weasyprint）；")
        print("3. pandoc是否安装（用于Markdown转PDF）。")