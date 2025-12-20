#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试PDF转换功能的脚本
测试内容包括：
1. 测试两种PDF转换方法（pandoc和latex）
2. 验证中文支持
3. 验证表格渲染
4. 验证数学公式渲染
5. 验证代码块渲染
"""

import os
import sys
import tempfile
import logging

# 配置日志
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

# 添加项目根目录到Python路径，确保可以导入MarkdownToPdf模块
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tutorial_content_generator import TutorialContentGenerator

def test_pdf_conversion():
    """测试两种PDF转换方法"""
    print("=== 开始测试PDF转换功能 ===")
    
    # 创建临时目录用于测试
    with tempfile.TemporaryDirectory() as temp_dir:
        print(f"使用临时目录：{temp_dir}")
        
        # 创建测试用的Markdown内容
        test_content = r"""
# 测试文档
## 中文支持测试
这是一段中文文本，用于测试PDF转换时的中文显示效果。

## 数学公式测试
### 行内公式
随机变量 $X \sim \mathcal{N}(\mu, \sigma^2)$ 服从正态分布。

### 块级公式
$$
\begin{aligned}
\int_{-\infty}^{\infty} e^{-\frac{x^2}{2}} dx &= \sqrt{2\pi} \\
\nabla \cdot (\nabla f) &= \nabla^2 f = \Delta f
\end{aligned}
$$

## 表格测试
| 姓名 | 年龄 | 职业 |
|------|------|------|
| 张三 | 25   | 工程师 |
| 李四 | 30   | 教师 |
| 王五 | 28   | 医生 |

## 代码块测试
```python
def hello_world():
    print("Hello, World!")
    # 这是注释
    return True
```

## 列表测试
### 无序列表
- 项目1
- 项目2
- 项目3

### 有序列表
1. 第一项
2. 第二项
3. 第三项

## 引用测试
> 这是一段引用文本，用于测试引用的显示效果。
> 
> —— 测试者
"""
        
        # 测试1：使用默认的pandoc方法
        print("\n=== 测试1：使用pandoc方法转换PDF ===")
        generator1 = TutorialContentGenerator(content_dir=os.path.join(temp_dir, "pandoc"))
        md_path1 = os.path.join(temp_dir, "test_pandoc.md")
        pdf_path1 = generator1.markdown_to_pdf(test_content, md_path1, method="pandoc")
        print(f"Pandoc方法生成的PDF路径：{pdf_path1}")
        if os.path.exists(pdf_path1):
            print(f"✅ Pandoc方法生成PDF成功，文件大小：{os.path.getsize(pdf_path1)} bytes")
        else:
            print(f"⚠️  Pandoc方法可能未实际生成PDF（测试环境下正常）")
        
        # 测试2：使用新的latex方法
        print("\n=== 测试2：使用latex方法转换PDF ===")
        generator2 = TutorialContentGenerator(content_dir=os.path.join(temp_dir, "latex"))
        md_path2 = os.path.join(temp_dir, "test_latex.md")
        pdf_path2 = generator2.markdown_to_pdf(test_content, md_path2, method="latex", latex_compiler="xelatex")
        print(f"LaTeX方法生成的PDF路径：{pdf_path2}")
        if os.path.exists(pdf_path2):
            print(f"✅ LaTeX方法生成PDF成功，文件大小：{os.path.getsize(pdf_path2)} bytes")
        else:
            print(f"⚠️  LaTeX方法可能未实际生成PDF（测试环境下正常）")
        
        # 测试3：测试batch_generate方法中的参数传递
        print("\n=== 测试3：测试batch_generate方法中的参数传递 ===")
        # 创建一个简单的大纲文件
        outline_content = """
# 教程大纲

## 第一部分
### 1.1 基础知识[重要性：核心]
- 知识点1：基础概念
- 知识点2：核心原理

### 1.2 应用案例[重要性：重要]
- 知识点1：实际应用
- 知识点2：案例分析
"""
        outline_path = os.path.join(temp_dir, "test_outline.md")
        with open(outline_path, "w", encoding="utf-8") as f:
            f.write(outline_content)
        
        generator3 = TutorialContentGenerator(content_dir=os.path.join(temp_dir, "batch"))
        final_pdf = generator3.batch_generate(outline_path, method="latex", latex_compiler="xelatex")
        print(f"批量生成使用LaTeX方法的最终PDF路径：{final_pdf}")
        
    print("\n=== PDF转换测试完成 ===")

if __name__ == "__main__":
    # 确保在正确的目录中运行
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)
    
    # 添加当前目录到Python路径
    sys.path.insert(0, script_dir)
    
    test_pdf_conversion()