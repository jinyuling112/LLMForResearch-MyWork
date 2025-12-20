#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
调试LaTeX转换问题的脚本
"""

import os
import tempfile
from MarkdownToPdf import MarkdownToPdfConverter

# 创建测试内容
test_content = r"""
# 测试文档

## 中文支持测试
这是一段中文文本，用于测试PDF转换时的中文显示效果。

## 数学公式测试
$$
\begin{aligned}
\int_{-\infty}^{\infty} e^{-\frac{x^2}{2}} dx &= \sqrt{2\pi} \\
\nabla \cdot (\nabla f) &= \nabla^2 f = \Delta f
\end{aligned}
$$

## 表格测试
| 列1 | 列2 | 列3 |
|-----|-----|-----|
| 行1 | 行1 | 行1 |
| 行2 | 行2 | 行2 |
| 行3 | 行3 | 行3 |

## 列表测试
1. 第一项
2. 第二项
3. 第三项

## 引用测试
> 这是一段引用文本，用于测试引用的显示效果。
> -- 测试者
"""

# 创建临时目录
temp_dir = tempfile.mkdtemp(prefix="latex_debug_")
print(f"临时目录: {temp_dir}")

# 创建转换器实例
converter = MarkdownToPdfConverter(temp_dir=temp_dir)

# 生成测试文件路径
md_path = os.path.join(temp_dir, "test.md")
latex_path = os.path.join(temp_dir, "test.tex")

# 保存Markdown文件
with open(md_path, "w", encoding="utf-8") as f:
    f.write(test_content)

print(f"\n=== 步骤1: 检查pandoc生成的原始LaTeX ===")
# 先使用pandoc生成原始LaTeX
import subprocess
try:
    cmd = ["pandoc", md_path, "-o", latex_path, "--pdf-engine", "xelatex", "-N", "--number-sections"]
    subprocess.run(cmd, check=True, capture_output=True, text=True)
    print(f"成功生成原始LaTeX文件: {latex_path}")
    
    # 读取原始LaTeX内容
    with open(latex_path, "r", encoding="utf-8") as f:
        raw_latex = f.read()
    print("\n原始LaTeX内容:")
    print("=" * 50)
    print(raw_latex)
    print("=" * 50)
except Exception as e:
    print(f"pandoc生成LaTeX失败: {e}")

print(f"\n=== 步骤2: 检查修改后的LaTeX ===")
# 现在使用转换器的完整流程
try:
    pdf_path = converter.markdown_to_pdf(test_content, md_path, method="latex")
    print(f"转换器生成的PDF路径: {pdf_path}")
    
    # 读取修改后的LaTeX内容
    with open(latex_path, "r", encoding="utf-8") as f:
        modified_latex = f.read()
    print("\n修改后的LaTeX内容:")
    print("=" * 50)
    print(modified_latex)
    print("=" * 50)
except Exception as e:
    print(f"转换器生成PDF失败: {e}")

print(f"\n调试完成，临时文件位于: {temp_dir}")
print("您可以手动检查LaTeX文件内容")
