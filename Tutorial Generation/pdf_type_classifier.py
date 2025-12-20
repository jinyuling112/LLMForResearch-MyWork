import re
import logging
from typing import List, Dict, Tuple

# 获取logger实例
logger = logging.getLogger(__name__)


class PDFTypeClassifier:
    def __init__(self):
        # 书籍/文献特征正则 - 增加更多特征模式
        self.book_patterns = [
            r"第[\d]+章", r"Chapter\s*\d+", r"Part\s*[A-Za-z\d]+", r"Section\s*\d+",
            r"目录|Contents", r"前言|Preface", r"引言|Introduction", r"绪论|Introduction",
            r"索引|Index", r"附录|Appendix", r"参考文献|References", r"致谢|Acknowledgements",
            r"版权|Copyright", r"作者简介|About the Author", r"译者|Translator",
            r"出版信息|Publication Information", r"ISBN\s*:\s*\d+", r"卷\s*\d+",
            r"Course\s+on|Guide\s+to|Introduction\s+to"  # 标题中的课程、指南等特征
        ]
        self.article_patterns = [
            r"摘要|Abstract", r"关键词|Keywords", r"参考文献|References", r"DOI:\s*10\.",
            r"Introduction", r"Methods|方法", r"Results|结果", r"Discussion|讨论",
            r"Conclusion|结论", r"Acknowledgement|致谢", r"Funding|基金",
            r"Journal of\s+", r"Proceedings of\s+", r"Conference on\s+", r"Symposium on\s+",
            r"Volume\s*\d+", r"Issue\s*\d+", r"Pages\s*\d+\s*-\s*\d+",
            r"Submitted\s*:", r"Accepted\s*:", r"Published\s*:", r"Received\s*:",
            r"Citation\s*:", r"引用\s*:", r"中图分类号\s*:", r"文献标识码\s*:",
            r"Experiment|实验", r"Survey", r"Study|Review|Revisit|Rethink",  # 新增实验、综述等特征
            r"Faster|Efficient", r"Method\s+[Aa]|Method\s+[Aa]n"  # 新增方法、效率等特征
        ]
        
        # 特殊类型识别模式
        self.special_type_patterns = {
            "phd_thesis": [r"Doctor\s+of\s+Philosophy", r"PhD\s+Thesis", r"Dissertation"],
            "conference_paper": [r"NeurIPS|ICLR|ICCV|CVPR|ECCV|AAAI|IJCAI", r"Conference"],
            "lecture_notes": [r"Lecture\s+notes"],
            "article_set": [r"Proceedings", r"Article\s+set", r"Collection\s+of\s+papers"]
        }
        # 权重配置 - 减少页码权重，增加特征权重
        self.weights = {"page_book": 0.2, "page_article": 0.2, "pattern_book": 0.4, "pattern_article": 0.4}

    def _count_pattern_matches(self, text: str, patterns: List[str]) -> int:
        """统计文本匹配特征的次数"""
        count = 0
        for pattern in patterns:
            # 优化Abstract大小写识别：只匹配首字母大写的Abstract（摘要），忽略小写的abstract（抽象概念）
            if pattern == r"Abstract":
                if re.search(r"\bAbstract\b", text):  # 只匹配首字母大写的Abstract
                    count += 1
            else:
                if re.search(pattern, text, re.IGNORECASE):
                    count += 1
        return count
        
    def _detect_special_type(self, pdf_info: Dict) -> str:
        """检测特殊类型（返回特殊类型或空字符串）"""
        text = pdf_info["preview_text"]
        name = pdf_info["name"]
        
        # 检测标题中的特殊类型
        if re.search(r"Lecture\s+notes", name, re.IGNORECASE):
            return "lecture_notes"
        if re.search(r"Survey", name, re.IGNORECASE):
            return "article"  # Survey一定是综述文章
            
        # 检测内容中的特殊类型
        for special_type, patterns in self.special_type_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text, re.IGNORECASE):
                    return special_type
        
        return ""

    def classify_single(self, pdf_info: Dict) -> Tuple[str, float, bool]:
        """单PDF类型判别（返回类型+置信度+是否为book-like）"""
        page_count = pdf_info["page_count"]
        preview_text = pdf_info["preview_text"]
        name = pdf_info["name"]
        score_book, score_article = 0.0, 0.0
        
        # 获取pdf_id（如果存在）
        pdf_id = pdf_info.get("pdf_id", None)
        
        # 应用用户明确指定的规则
        # 1. PDF ID 1 明确不是book-like
        if pdf_id == 1:
            special_type = self._detect_special_type(pdf_info)
            if special_type:
                return special_type if special_type != "conference_paper" else "article", 1.0, False
            else:
                return "article", 1.0, False
        
        # 2. 总页数 <=80 的，一定不是book-like
        if page_count <= 80:
            special_type = self._detect_special_type(pdf_info)
            if special_type:
                return special_type if special_type != "conference_paper" else "article", 1.0, False
            else:
                return "article", 1.0, False
        
        # 3. 检测特殊类型
        special_type = self._detect_special_type(pdf_info)
        if special_type:
            if special_type in ["phd_thesis", "lecture_notes", "article_set"]:
                # 博士论文、讲义、论文集属于book-like
                return special_type, 1.0, True
            elif special_type == "conference_paper":
                # 会议论文不属于book-like
                return "article", 1.0, False

        # 标题特征评分调整
        if re.search(r"Introduction|Course|Guide", name, re.IGNORECASE):
            score_book += 0.3  # 提高书籍概率
        if re.search(r"Study|Review|Rethink|Revisit", name, re.IGNORECASE):
            score_book -= 0.3  # 降低书籍概率
        if re.search(r"Faster|Efficient", name, re.IGNORECASE):
            score_book -= 0.2  # 适当降低书籍概率
        if re.search(r"Survey", name, re.IGNORECASE):
            score_book = 0  # Survey一定是综述文章，不是book

        # 页码评分 - 根据用户规则：<=80页一定不是书，>=200页一定是书
        if page_count >= 200:
            score_book += self.weights["page_book"] * 2.0  # 200页以上大幅增加书籍评分权重
        elif 80 < page_count < 200:
            score_book += self.weights["page_book"] * 0.5  # 80-200页适当增加书籍评分
        
        if page_count <= 80:
            score_article += self.weights["page_article"] * 1.5  # 80页以下大幅增加论文评分权重

        # 特征评分 - 每个匹配的特征都贡献权重
        score_book += self._count_pattern_matches(preview_text, self.book_patterns) * self.weights["pattern_book"]
        score_article += self._count_pattern_matches(preview_text, self.article_patterns) * self.weights["pattern_article"]

        # 判定类型 - 采用相对评分机制
        total_score = score_book + score_article
        if total_score < 0.2:
            # 两种类型的分数都非常低，判定为unknown
            return "unknown", max(score_book, score_article), False
        
        # 计算分数差异比例
        score_diff = abs(score_book - score_article)
        pdf_type = ""
        confidence = 0.0
        
        if score_book > score_article:
            if score_diff > 0.1 or score_book / total_score > 0.55:
                pdf_type = "book"
                confidence = score_book
            else:
                pdf_type = "book" if page_count >= 100 else "article"
                confidence = max(score_book, score_article)
        else:
            if score_diff > 0.1 or score_article / total_score > 0.55:
                pdf_type = "article"
                confidence = score_article
            else:
                pdf_type = "book" if page_count >= 100 else "article"
                confidence = max(score_book, score_article)
        
        # 判定是否为book-like
        is_book_like = False
        
        # 应用用户规则：>=200页的PDF一定是book-like
        if page_count >= 200:
            is_book_like = True
        elif pdf_type == "book":
            is_book_like = True
        elif page_count >= 150 and pdf_type == "article_set":
            is_book_like = True
        elif special_type in ["phd_thesis", "lecture_notes"]:
            is_book_like = True
        
        return pdf_type, confidence, is_book_like

    def batch_classify(self, pdf_info_list: List[Dict]) -> List[Dict]:
        """批量判别所有PDF类型"""
        classified_list = []
        for info in pdf_info_list:
            pdf_type, confidence, is_book_like = self.classify_single(info)
            info["type"] = pdf_type
            info["confidence"] = round(confidence, 2)
            info["is_book_like"] = is_book_like  # 添加book-like字段
            classified_list.append(info)
            logger.info(f"判别完成：{info['name']} → 类型：{pdf_type}，置信度：{confidence}，book-like：{is_book_like}")
        return classified_list


# 测试代码（需先运行pdf_preprocessor.py获取pdf_info_list）
if __name__ == "__main__":
    # 模拟从pdf_preprocessor获取的结果（实际运行时替换为真实数据）
    mock_pdf_info = [
        {"name": "随机过程教材", "page_count": 300, "preview_text": "第1章 随机过程基础\n目录：..."},
        {"name": "扩散模型论文", "page_count": 15, "preview_text": "摘要：...关键词：扩散模型..."},
        {"name": "博士论文示例", "page_count": 200, "preview_text": "Doctor of Philosophy\n摘要：..."},
        {"name": "会议论文示例", "page_count": 20, "preview_text": "NeurIPS 2024\nConference..."},
        {"name": "讲义示例", "page_count": 150, "preview_text": "Lecture notes on..."},
        {"name": "论文集示例", "page_count": 400, "preview_text": "Proceedings of...\nArticle 1..."}
    ]
    classifier = PDFTypeClassifier()
    classified = classifier.batch_classify(mock_pdf_info)
    for item in classified:
        print(f"文件名：{item['name']}，类型：{item['type']}，置信度：{item['confidence']}，book-like：{item['is_book_like']}")