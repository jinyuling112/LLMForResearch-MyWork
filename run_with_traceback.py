import traceback
import sys

# 确保可以导入LLM模块
sys.path.insert(0, '.')

try:
    # 导入并执行主脚本
    import analyze_pdf_with_doubao
    analyze_pdf_with_doubao.analyze_pdf()
except Exception as e:
    print("执行主脚本时发生错误:")
    traceback.print_exc()
    sys.exit(1)
