import os
import sys
import importlib
import ctypes

# 定义GTK+的安装路径
gtk_path = r"C:\Program Files\GTK3-Runtime Win64\bin"

def fix_weasyprint_dll_loading():
    """
    修复WeasyPrint的DLL加载问题。
    这个函数会在导入WeasyPrint之前执行以下操作：
    1. 添加GTK+的DLL目录到搜索路径
    2. 直接加载关键的DLL文件以确保它们可用
    3. 设置相关的环境变量
    """
    print("正在修复WeasyPrint DLL加载问题...")
    
    # 1. 添加GTK+的DLL目录到搜索路径
    if os.path.exists(gtk_path):
        try:
            if hasattr(os, 'add_dll_directory'):
                os.add_dll_directory(gtk_path)
                print(f"✓ 已添加DLL目录: {gtk_path}")
            
            # 2. 设置PATH环境变量
            if gtk_path not in os.environ.get('PATH', ''):
                os.environ['PATH'] = gtk_path + ';' + os.environ.get('PATH', '')
                print(f"✓ 已将GTK路径添加到PATH环境变量")
            
            # 3. 设置WEASYPRINT_DLL_DIRECTORIES环境变量
            os.environ['WEASYPRINT_DLL_DIRECTORIES'] = gtk_path
            print(f"✓ 已设置WEASYPRINT_DLL_DIRECTORIES环境变量: {gtk_path}")
            
            # 4. 直接加载关键的DLL文件
            key_dlls = [
                'libglib-2.0-0.dll',
                'libgobject-2.0-0.dll',
                'libharfbuzz-0.dll',
                'libpango-1.0-0.dll'
            ]
            
            for dll_name in key_dlls:
                dll_path = os.path.join(gtk_path, dll_name)
                if os.path.exists(dll_path):
                    try:
                        # 使用ctypes直接加载DLL
                        ctypes.CDLL(dll_path)
                        print(f"✓ 成功直接加载DLL: {dll_name}")
                    except Exception as e:
                        print(f"✗ 直接加载DLL失败: {dll_name} - {str(e)}")
                else:
                    print(f"✗ DLL文件不存在: {dll_name}")
                    
        except Exception as e:
            print(f"✗ 修复过程中出现错误: {str(e)}")
            import traceback
            traceback.print_exc()
    else:
        print(f"✗ GTK路径不存在: {gtk_path}")

# 在导入WeasyPrint之前调用修复函数
if __name__ == "__main__":
    fix_weasyprint_dll_loading()
    
    # 尝试导入WeasyPrint
    print("\n尝试导入WeasyPrint...")
    try:
        from weasyprint import HTML
        print("✓ WeasyPrint导入成功!")
        
        # 测试PDF生成
        html_content = "<h1>测试WeasyPrint</h1><p>这是一个测试页面。</p>"
        pdf_path = "./test_weasyprint_fixed.pdf"
        HTML(string=html_content).write_pdf(pdf_path)
        print(f"✓ 成功生成PDF文件: {pdf_path}")
        
    except Exception as e:
        print(f"✗ WeasyPrint导入或使用失败: {str(e)}")
        import traceback
        traceback.print_exc()
