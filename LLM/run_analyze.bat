@echo off
REM 批处理脚本，用于运行PDF分析工具

cd /d "C:\Users\jinyuling\Desktop\LLMForResearch-main\LLM"
echo 当前工作目录: %cd%

echo 激活虚拟环境...
call "C:\Users\jinyuling\Desktop\LLMForResearch-main\.venv\Scripts\activate.bat"

if errorlevel 1 (
    echo 激活虚拟环境失败!
    pause
    exit /b 1
)

echo 虚拟环境激活成功

echo 运行PDF分析脚本...
python analyze_pdf_with_doubao.py

if errorlevel 1 (
    echo 脚本运行失败!
    pause
    exit /b 1
)

echo 脚本运行完成
pause
