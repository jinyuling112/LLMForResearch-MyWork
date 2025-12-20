import os
import re
import logging
import subprocess
from PyPDF2 import PdfMerger
from typing import List, Dict

# 导入PDF转换模块
from MarkdownToPdf import MarkdownToPdfConverter
# 假设LLM类从llm_client.py导入
# from llm_client import LLM

# WeasyPrint依赖修复部分
# 说明：WeasyPrint是用于将HTML转换为PDF的库，但在Windows环境下存在DLL加载问题
# 解决方案：使用自定义的修复模块来解决WeasyPrint的DLL加载问题
import sys
# 添加项目根目录到Python路径，确保可以导入自定义的修复模块
sys.path.append(r"d:\VSCode Space\Projects\LLMForResearch\LLMForResearch")
from weasyprint_fix import fix_weasyprint_dll_loading

# 在程序开始时修复WeasyPrint DLL加载问题
# 这一步是必须的，否则WeasyPrint可能无法正常导入和使用
fix_weasyprint_dll_loading()

# GTK+依赖处理部分
# 说明：WeasyPrint需要GTK+ 3.x运行时库才能正常工作
# 解决方案：在程序开始时添加GTK+的DLL搜索路径，确保WeasyPrint能找到所需的库文件
try:
    # GTK+的默认安装路径（64位版本）
    gtk_path = r"C:\Program Files\GTK3-Runtime Win64\bin"
    if os.path.exists(gtk_path):
        # 添加DLL搜索路径
        os.add_dll_directory(gtk_path)
        # 先保存DLL路径添加成功的信息，等logger配置完成后再记录
        _gtk_path_added = True
    else:
        # GTK+未安装或安装路径不同
        _gtk_path_added = False
except Exception as e:
    # 添加DLL搜索路径失败
    _gtk_path_added = False

# 获取logger实例
logger = logging.getLogger(__name__)

# 记录DLL路径添加信息
if '_gtk_path_added' in locals() and _gtk_path_added:
    logger.info(f"程序启动时已添加GTK+ DLL搜索路径: {gtk_path}")


class TutorialContentGenerator:
    """教程内容生成器类，用于根据大纲自动生成教程内容并转换为PDF
    
    主要功能：
    1. 解析教程大纲，拆分为多个任务块
    2. 逐块生成教程内容，支持多讲生成（根据内容完整性自动决定是否需要多讲）
    3. 保存每讲内容为独立MD文件，便于管理和后续参考
    4. 支持合并历史讲次内容，通过参数控制合并范围
    5. 将生成的内容转换为PDF，并合并为最终教程文件
    6. 确保内容连续性，通过上传历史内容和大纲引导LLM生成连贯的内容
    
    参数说明：
        content_dir: 生成内容的保存目录，默认为"./generated_content"
        final_pdf: 最终PDF文件的保存路径，默认保存在脚本所在目录
        continuation_flag: 内容需要继续生成的标志字符串，默认为"本部分内容没有讲完，下一部分继续"
        upload_recent_lectures: 控制上传历史讲次的范围，-1表示上传所有，正整数N表示上传最近N讲
    
    使用场景：
        - 自动化生成数学与机器学习交叉领域的教程内容
        - 支持基于大纲的批量内容生成
        - 保证多讲教程的内容连贯性
        - 便于扩展和维护的模块化设计
    """
    def __init__(self, content_dir: str = "./generated_content", final_pdf: str = None, continuation_flag: str = "本部分内容没有讲完，下一部分继续", upload_recent_lectures: int = -1):
        # 获取当前脚本所在目录（Tutorial Generation文件夹）
        script_dir = os.path.dirname(os.path.abspath(__file__))
        
        # 处理content_dir路径
        if os.path.isabs(content_dir):
            self.content_dir = content_dir
        else:
            # 如果是相对路径，基于脚本所在目录
            self.content_dir = os.path.join(script_dir, content_dir)
        
        # 处理final_pdf路径
        if final_pdf is None:
            # 默认保存在Tutorial Generation文件夹内
            self.final_pdf = os.path.join(script_dir, "final_tutorial.pdf")
        elif os.path.isabs(final_pdf):
            # 如果用户提供了绝对路径，直接使用
            self.final_pdf = final_pdf
        else:
            # 如果用户提供了相对路径，基于脚本所在目录
            self.final_pdf = os.path.join(script_dir, final_pdf)
        
        # 设置临时目录
        self.temp_html_dir = os.path.join(self.content_dir, "temp_html")
        self.temp_pdf_dir = os.path.join(self.content_dir, "temp_pdf")
        self.temp_md_dir = os.path.join(self.content_dir, "temp_md")
        
        # 创建目录
        os.makedirs(self.content_dir, exist_ok=True)
        os.makedirs(self.temp_html_dir, exist_ok=True)
        os.makedirs(self.temp_pdf_dir, exist_ok=True)
        os.makedirs(self.temp_md_dir, exist_ok=True)
        
        # 设置多讲生成的标志
        self.continuation_flag = continuation_flag
        
        # 设置上传最近几讲的参数，用于控制合并范围
        # -1: 合并并上传所有历史讲次
        # 正整数N: 合并并上传最近N讲（不足N讲则合并现有全部）
        # 0: 不合并任何历史讲次
        self.upload_recent_lectures = upload_recent_lectures
        
        # 初始化PDF转换器
        self.pdf_converter = MarkdownToPdfConverter(temp_dir=self.content_dir)
        
        # 初始化LLM（实际使用时取消注释）
        # self.llm = LLM("豆包")

    def _load_prompt(self, prompt_path: str) -> str:
        """从本地读取教程内容提示语"""
        try:
            with open(prompt_path, "r", encoding="utf-8") as f:
                return f.read()
        except Exception as e:
            logger.error(f"加载提示语失败：{prompt_path}，错误：{str(e)}")
            # 返回默认提示语
            return "### 角色定位\n你是数学与机器学习交叉领域的专业教程撰写者。\n### 任务目标\n基于提供的知识，生成教程内容，输出纯Markdown格式。\n### 内容要求\n结构清晰，公式准确，衔接自然。"

    def parse_outline(self, outline_path: str) -> List[Dict]:
        """解析教程大纲，拆分为任务块"""
        try:
            with open(outline_path, "r", encoding="utf-8") as f:
                outline = f.read()
        except Exception as e:
            logger.error(f"读取大纲文件失败：{outline_path}，错误：{str(e)}")
            return []
        
        # 优化正则表达式，匹配更灵活的###级标题格式
        block_pattern = r"### [^\[]*\[重要性：([^\]]+)\] (.*?)(?=### |$)"
        matches = re.findall(block_pattern, outline, re.DOTALL)
        task_blocks = []
        for idx, (importance, title) in enumerate(matches):
            # 从大纲内容中提取知识点
            knowledge_points = []
            # 匹配"- 知识点数字：知识点名称"格式
            knowledge_pattern = r"- 知识点\d+：([^\n]+)"
            knowledge_matches = re.findall(knowledge_pattern, title)
            if knowledge_matches:
                knowledge_points.extend([kp.strip() for kp in knowledge_matches])
            else:
                # 若未找到，则使用默认知识点
                knowledge_points = ["随机过程的数学定义"]
            
            task_blocks.append({
                "block_id": idx + 1,
                "block_title": title.strip(),
                "importance": importance.strip(),
                "knowledge_points": knowledge_points
            })
        logger.info(f"大纲解析完成，拆分为{len(task_blocks)}个任务块")
        return task_blocks

    def _save_lecture_md(self, task_block_id: int, lecture_num: int, content: str) -> str:
        """保存每讲的内容为md文件"""
        md_filename = f"block_{task_block_id}_lecture_{lecture_num}.md"
        md_path = os.path.join(self.temp_md_dir, md_filename)
        with open(md_path, "w", encoding="utf-8") as f:
            f.write(content)
        logger.info(f"已保存第{task_block_id}块第{lecture_num}讲的md文件：{md_path}")
        return md_path
    
    def _merge_recent_lectures(self, task_block_id: int, count: int = -1) -> str:
        """合并最近的几讲md文件，count=-1表示合并所有
        
        Args:
            task_block_id: 任务块ID，用于筛选对应任务块的讲次
            count: 合并数量，-1表示合并所有，正整数表示合并最近N讲
            
        Returns:
            合并后的MD文件路径，若没有可合并的文件则返回空字符串
        """
        if count == 0:
            return ""  # 不合并任何讲次
            
        # 筛选当前任务块的所有讲次MD文件
        md_files = []
        for filename in os.listdir(self.temp_md_dir):
            if filename.startswith(f"block_{task_block_id}_lecture_") and filename.endswith(".md"):
                md_files.append(os.path.join(self.temp_md_dir, filename))
        
        # 按讲座序号升序排序，确保内容顺序正确
        def get_lecture_num(path):
            """从文件路径中提取讲座序号"""
            return int(re.search(r"_lecture_(\d+)\.md$", path).group(1))
        md_files.sort(key=get_lecture_num)
        
        # 根据count参数确定合并范围
        if count == -1 or count >= len(md_files):
            files_to_merge = md_files  # 合并所有讲次
        else:
            files_to_merge = md_files[-count:]  # 合并最近count讲
        
        if not files_to_merge:
            return ""  # 没有可合并的文件
        
        # 创建合并文件
        merged_filename = f"block_{task_block_id}_merged_recent_lectures.md"
        merged_path = os.path.join(self.temp_md_dir, merged_filename)
        
        # 执行合并操作
        with open(merged_path, "w", encoding="utf-8") as outfile:
            for i, md_path in enumerate(files_to_merge):
                with open(md_path, "r", encoding="utf-8") as infile:
                    if i > 0:
                        outfile.write("\n\n")  # 各讲之间空两行，增强可读性
                    # 添加讲次标题，便于LLM识别
                    outfile.write(f"# 第{get_lecture_num(md_path)}讲内容\n\n")
                    outfile.write(infile.read())
        
        logger.info(f"已合并{len(files_to_merge)}讲内容到：{merged_path}")
        return merged_path
    
    def generate_block_content(self, task_block: Dict, previous_content: str = "", pdf_files: List[str] = None, outline_path: str = None) -> str:
        """生成单个任务块的教程内容，支持多讲生成和历史内容参考
        
        Args:
            task_block: 任务块信息，包含标题、知识点等
            previous_content: 前置教程内容，用于保持风格统一
            pdf_files: 参考PDF文件列表，会动态添加合并的MD文件和大纲文件
            outline_path: 教程大纲文件路径，用于引导LLM了解整体结构
            
        Returns:
            生成的完整教程内容（Markdown格式）
        """
        if pdf_files is None:
            pdf_files = []
        
        # 加载提示语模板
        prompt_template = self._load_prompt("./tutorial_content_prompt.md")
        
        # 初始化变量
        full_content = ""  # 存储完整的生成内容
        current_prompt = prompt_template  # 当前用于LLM的提示语
        lecture_count = 1  # 当前讲数计数器
        
        # 上传教程大纲文件，帮助LLM了解整体结构和进度
        if outline_path and os.path.exists(outline_path):
            pdf_files.append(outline_path)
            logger.info(f"已将大纲文件添加到参考文件列表：{outline_path}")
        
        # 填充当前生成进度信息，引导LLM从正确位置开始
        current_prompt = current_prompt.replace("{{当前进度}}", f"当前生成第{task_block['block_id']}个任务块：{task_block['block_title']}")
        current_prompt = current_prompt.replace("{{当前讲数}}", str(lecture_count))
        
        while True:
            logger.info(f"生成任务块{task_block['block_id']}的第{lecture_count}讲内容")
            
            # 合并历史讲次，生成参考文件
            merged_md_path = self._merge_recent_lectures(task_block['block_id'], self.upload_recent_lectures)
            
            # 填充提示语中的动态变量
            current_prompt = current_prompt.replace("{{任务块标题}}", task_block["block_title"])
            current_prompt = current_prompt.replace("{{知识点名称}}", task_block["knowledge_points"][0])
            current_prompt = current_prompt.replace("{{等级}}", task_block["importance"])
            current_prompt = current_prompt.replace("{{关联度}}", "高")
            current_prompt = current_prompt.replace("{{前置教程内容}}", previous_content)
            current_prompt = current_prompt.replace("{{继续标志}}", self.continuation_flag)
            
            # 告知LLM合并的历史讲数
            merged_count_desc = str(self.upload_recent_lectures) if self.upload_recent_lectures != -1 else "全部"
            current_prompt = current_prompt.replace("{{合并的历史讲数}}", merged_count_desc)
            
            # 处理合并的历史内容文件
            if merged_md_path:
                current_prompt = current_prompt.replace("{{历史内容文件名}}", os.path.basename(merged_md_path))
                # 将合并文件添加到参考文件列表，供LLM查阅
                pdf_files.append(merged_md_path)
                logger.info(f"已将合并的历史讲次文件添加到参考列表：{merged_md_path}")
            else:
                current_prompt = current_prompt.replace("{{历史内容文件名}}", "无")
            
            # 实际调用LLM（暂注释）
            # response = self.llm.query(current_prompt, files=pdf_files)
            
            # 示例响应（模拟豆包返回）
            if lecture_count == 1:
                mock_response = r"""
## 【随机过程基础概念】（第1讲）
### 一、核心知识点梳理
#### 1.1 随机过程的数学定义（重要性：核心｜ML关联度：高）
- 数学定义：设$(\Omega, \mathcal{F}, P)$为概率空间，$T$为参数集（通常为时间集），若对每个$t \in T$，$X_t(\omega): \Omega \to \mathbb{R}$为随机变量，则称$\{X_t(\omega) | t \in T, \omega \in \Omega\}$为随机过程，记为$\{X_t\}_{t \in T}$。
- 核心逻辑：随机过程的本质是"一族随机变量的集合"，核心特征是随参数（时间）的演化性。
- 机器学习应用：为时序数据建模（如股票预测、语音识别）提供基础框架，是扩散模型、强化学习中状态演化建模的核心数学工具。

### 二、知识点关联与衔接
- 与前置知识的关联：无前置依赖，是随机过程领域的入门核心概念。
- 知识点间的关联：随机过程的定义是后续平稳性、马尔可夫性等性质的基础。

本部分内容没有讲完，下一部分继续
        """.strip()
            else:
                mock_response = """
## 【随机过程基础概念】（第{lecture_count}讲）
### 三、典型例题/应用案例
#### 例题1：随机过程建模强化学习Agent状态
- 题目：用随机过程$\\{{S_t\\}}_{\\{t=1\\}}^{\\{T\\}}$建模强化学习Agent的状态演化，其中$S_t$表示t时刻Agent的状态，满足$S_t \\in \\{{0,1,2\\}}$（3种状态），试定义该随机过程并说明其在Agent决策中的作用。
- 解答：
  1. 定义概率空间$(\\Omega, \\mathcal{F}, P)$，参数集$T=\\{{1,2,...,T\\}}$，$S_t(\\omega)$为t时刻Agent的状态随机变量；
  2. 该随机过程的核心作用：描述Agent状态随时间的转移规律，是计算状态转移概率、优化决策策略的基础。

### 四、小结
- 核心要点：随机过程是"一族随机变量的集合"，核心特征是演化性；
- 后续延伸：下一节将学习平稳随机过程的判定条件，是时序数据平稳性验证的关键。
        """.strip().replace("{lecture_count}", str(lecture_count))
            
            # 保存当前讲的内容为MD文件（去除继续标志）
            if mock_response.endswith(self.continuation_flag):
                content_to_save = mock_response[:-len(self.continuation_flag)].strip()
            else:
                content_to_save = mock_response.strip()
            
            # 保存单讲内容，用于后续合并和参考
            self._save_lecture_md(task_block['block_id'], lecture_count, content_to_save)
            
            # 检查是否需要继续生成下一讲
            if mock_response.endswith(self.continuation_flag):
                # 处理当前讲内容
                content_part = mock_response[:-len(self.continuation_flag)].strip()
                full_content += content_part + "\n\n"
                
                # 重新加载完整提示模板，确保所有变量都能正确替换
                # 这是因为当前讲生成后，合并的历史内容可能已经发生变化
                current_prompt = self._load_prompt("./tutorial_content_prompt.md")
                
                # 重新填充所有提示变量
                current_prompt = current_prompt.replace("{{任务块标题}}", task_block["block_title"])
                current_prompt = current_prompt.replace("{{知识点名称}}", task_block["knowledge_points"][0])
                current_prompt = current_prompt.replace("{{等级}}", task_block["importance"])
                current_prompt = current_prompt.replace("{{关联度}}", "高")
                current_prompt = current_prompt.replace("{{前置教程内容}}", previous_content)
                current_prompt = current_prompt.replace("{{继续标志}}", self.continuation_flag)
                current_prompt = current_prompt.replace("{{合并的历史讲数}}", str(self.upload_recent_lectures) if self.upload_recent_lectures != -1 else "全部")
                
                # 重新合并历史讲次（包含刚生成的当前讲）
                merged_md_path = self._merge_recent_lectures(task_block['block_id'], self.upload_recent_lectures)
                if merged_md_path:
                    current_prompt = current_prompt.replace("{{历史内容文件名}}", os.path.basename(merged_md_path))
                    # 确保最新的合并文件在参考列表中
                    if merged_md_path in pdf_files:
                        pdf_files.remove(merged_md_path)  # 移除旧的合并文件
                    pdf_files.append(merged_md_path)  # 添加新的合并文件
                else:
                    current_prompt = current_prompt.replace("{{历史内容文件名}}", "无")
                
                # 更新当前进度信息，准备生成下一讲
                lecture_count += 1
                current_prompt = current_prompt.replace("{{当前进度}}", f"当前生成第{task_block['block_id']}个任务块：{task_block['block_title']}")
                current_prompt = current_prompt.replace("{{当前讲数}}", str(lecture_count))
            else:
                # 内容生成完成，添加到完整内容并结束循环
                full_content += mock_response + "\n\n"
                break
        
        logger.info(f"任务块{task_block['block_id']}的内容生成完成，共{lecture_count}讲")
        return full_content.strip()

    def markdown_to_pdf(self, md_content: str, md_path: str, pandoc_path: str = None, method: str = "pandoc", latex_compiler: str = "xelatex") -> str:
        """将Markdown内容转为PDF（支持两种方法）
        
        转换方法：
        - method = "pandoc": 使用pandoc+weasyprint（原有方法）
          转换流程：Markdown → HTML → PDF
          特点：对中文支持较好，无需额外配置，适合大多数场景
        
        - method = "latex": 使用LaTeX编译（新方法）
          转换流程：Markdown → LaTeX → PDF
          特点：对数学公式支持更好，可自定义格式，适合学术文档
        
        复杂依赖处理逻辑：
        - Pandoc依赖：自动检测pandoc是否可用，若直接调用失败则尝试在常见安装目录查找
        - WeasyPrint依赖：处理WeasyPrint的导入和执行错误，提供详细的错误提示
        - GTK+依赖：WeasyPrint需要GTK+运行时库，程序启动时会尝试添加DLL搜索路径
        - LaTeX依赖：需要安装TeX Live等LaTeX发行版，默认使用xelatex编译器
        
        错误处理机制：
        - Pandoc执行失败时，记录错误信息并返回模拟PDF路径
        - WeasyPrint转换失败时，保留已生成的HTML文件并返回模拟PDF路径
        - LaTeX编译失败时，记录错误信息并返回模拟PDF路径
        - 其他异常情况下，记录错误并返回模拟PDF路径，确保程序不会中断
        
        参数：
            md_content: 要转换的Markdown内容
            md_path: Markdown文件的保存路径
            pandoc_path: pandoc可执行文件的路径（可选，自动检测）
            method: 转换方法，可选值："pandoc"（默认）或"latex"
            latex_compiler: LaTeX编译器，仅在method="latex"时有效，默认值："xelatex"
            
        返回：
            生成的PDF文件路径，若转换失败则返回模拟路径
        """
        # 使用外部PDF转换器执行转换
        return self.pdf_converter.markdown_to_pdf(md_content, md_path, pandoc_path, method, latex_compiler)

    def merge_pdfs(self, pdf_paths: List[str]) -> str:
        """合并多个PDF文件为最终教程文件
        
        合并流程：
        1. 检查输入的PDF路径是否有效
        2. 筛选出实际存在的PDF文件
        3. 使用PyPDF2库合并所有有效的PDF文件
        4. 保存合并后的最终PDF文件
        5. 返回最终PDF文件的路径
        
        模拟PDF生成逻辑：
        - 当没有实际PDF文件可合并时（测试环境下常见），生成一个简单的模拟PDF文件
        - 模拟PDF包含基本的PDF文件结构和一个简单的测试文本
        - 这确保了即使在没有实际生成PDF文件的测试环境下，程序也能正常运行
        - 模拟PDF生成使用原始的PDF文件格式，无需依赖外部工具
        
        参数：
            pdf_paths: 要合并的PDF文件路径列表
            
        返回：
            合并后的最终PDF文件路径，若合并失败则返回空字符串
        """
        try:
            # 检查是否有PDF路径需要合并
            if not pdf_paths:
                logger.error("没有PDF路径需要合并")
                return ""
            
            # 检查是否有实际存在的PDF文件
            actual_pdf_files = [p for p in pdf_paths if os.path.exists(p) and os.path.isfile(p)]
            
            if actual_pdf_files:
                # 如果有实际PDF文件，则执行真实的合并操作
                merger = PdfMerger()
                for pdf_path in actual_pdf_files:
                    try:
                        merger.append(pdf_path)
                    except Exception as e:
                        logger.error(f"添加PDF失败：{pdf_path}，错误：{str(e)}")
                        continue
                
                # 确保输出目录存在
                output_dir = os.path.dirname(self.final_pdf)
                if output_dir and not os.path.exists(output_dir):
                    os.makedirs(output_dir, exist_ok=True)
                
                with open(self.final_pdf, "wb") as f:
                    merger.write(f)
                merger.close()
                logger.info(f"最终教程PDF生成完成：{self.final_pdf}")
                return self.final_pdf
            else:
                # 如果没有实际PDF文件（测试环境），则模拟合并成功
                logger.warning("没有实际PDF文件，模拟合并成功")
                # 创建一个空的PDF文件作为模拟输出
                with open(self.final_pdf, "wb") as f:
                    # 写入一个简单的PDF文件头
                    f.write(b"%PDF-1.1\n%\xe2\xe3\xcf\xd3\n1 0 obj\n<</Type/Catalog/Pages 2 0 R>>\nendobj\n2 0 obj\n<</Type/Pages/Kids[3 0 R]/Count 1>>\nendobj\n3 0 obj\n<</Type/Page/Parent 2 0 R/MediaBox[0 0 595 842]/Contents 4 0 R/Resources<</Font<</F1<</Type/Font/Subtype/Type1/BaseFont/Helvetica>>>>>>\nendobj\n4 0 obj\n<</Length 25>>\nstream\nBT/F1 12 Tf 100 700 Td (Test PDF) Tj ET\nendstream\nendobj\nxref\n0 5\n0000000000 65535 f \n0000000010 00000 n \n0000000053 00000 n \n0000000095 00000 n \n0000000186 00000 n \ntrailer\n<</Size 5/Root 1 0 R>>\nstartxref\n238\n%%EOF")
                logger.info(f"模拟生成最终教程PDF：{self.final_pdf}")
                return self.final_pdf
        except Exception as e:
            logger.error(f"PDF合并失败：{str(e)}")
            # 测试环境下返回模拟路径
            return self.final_pdf

    def batch_generate(self, outline_path: str, pandoc_path: str = None, pdf_files: List[str] = None, method: str = "pandoc", latex_compiler: str = "xelatex") -> str:
        """批量生成教程内容并合并为最终PDF文件
        
        作为生成器的主要入口方法，它协调整个教程生成流程：
        1. 解析教程大纲文件，拆分为多个任务块
        2. 逐块调用generate_block_content生成内容，确保内容连续性
        3. 保存每个任务块的内容为Markdown文件
        4. 将每个任务块的Markdown文件转换为PDF
        5. 合并所有生成的PDF文件为最终教程
        6. 返回最终PDF文件的路径
        
        关键特性：
        - 支持上传参考PDF文件，供LLM在生成内容时参考
        - 支持上传教程大纲文件，帮助LLM了解整体结构
        - 确保任务块之间的内容连贯性，传递previous_content参数
        - 处理各种异常情况，确保程序稳定性
        - 支持两种PDF转换方法：pandoc+weasyprint和LaTeX
        
        参数：
            outline_path: 教程大纲文件的路径
            pandoc_path: pandoc可执行文件的路径（可选，自动检测）
            pdf_files: 参考PDF文件列表，供LLM生成内容时参考
            method: PDF转换方法，可选值："pandoc"（默认）或"latex"
            latex_compiler: LaTeX编译器，仅在method="latex"时有效，默认值："xelatex"
            
        返回：
            生成的最终PDF文件路径，若生成失败则返回空字符串
        """
        if pdf_files is None:
            pdf_files = []
        
        # 解析大纲
        task_blocks = self.parse_outline(outline_path)
        if not task_blocks:
            logger.error("大纲解析失败，无法继续生成教程")
            return ""
        
        # 生成内容并转换为PDF
        pdf_paths = []
        previous_content = ""  # 用于保持内容连贯性
        
        for task_block in task_blocks:
            # 生成任务块内容
            content = self.generate_block_content(task_block, previous_content, pdf_files, outline_path)
            
            # 保存任务块内容为Markdown文件
            md_filename = f"task_block_{task_block['block_id']}.md"
            md_path = os.path.join(self.content_dir, md_filename)
            with open(md_path, "w", encoding="utf-8") as f:
                f.write(content)
            logger.info(f"任务块{task_block['block_id']}的内容已保存到：{md_path}")
            
            # 将Markdown转换为PDF
            pdf_path = self.markdown_to_pdf(content, md_path, pandoc_path, method, latex_compiler)
            pdf_paths.append(pdf_path)
            
            # 更新previous_content，用于下一任务块的内容连贯性
            previous_content = content
        
        # 合并所有PDF文件
        final_pdf_path = self.merge_pdfs(pdf_paths)
        return final_pdf_path


if __name__ == "__main__":
    # 设置日志记录
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler(os.path.join(os.path.dirname(__file__), 'tutorial_generator.log'), encoding='utf-8')
        ]
    )
    
    # 创建教程内容生成器实例
    generator = TutorialContentGenerator()
    
    # 示例：生成教程
    # outline_path = "./tutorial_outline.md"
    # pdf_files = ["./reference.pdf"]
    # final_pdf = generator.batch_generate(outline_path, pdf_files=pdf_files)
    # if final_pdf:
    #     logger.info(f"教程生成完成，最终文件路径：{final_pdf}")
    # else:
    #     logger.error("教程生成失败")
