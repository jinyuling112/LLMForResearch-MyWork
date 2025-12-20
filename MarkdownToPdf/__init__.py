#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MarkdownToPdf模块
用于将Markdown内容转换为PDF文件，支持两种转换方法：
1. pandoc+weasyprint：原有方法，对中文支持较好
2. LaTeX：新方法，对数学公式和专业排版支持更好
"""

from .markdown_to_pdf_converter import MarkdownToPdfConverter

__all__ = ['MarkdownToPdfConverter']
__version__ = '1.0.0'
