#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
火车票重命名工具 - Web 版启动脚本（调试模式）
如果 run.bat 出问题，可以用这个脚本启动
"""

import sys
import os
import io

# UTF-8 编码
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

print("\n" + "="*70)
print("火车票重命名工具 - Web 版启动脚本（调试模式）")
print("="*70 + "\n")

# 步骤 1: 检查 Python 版本
print("[*] 检查 Python 版本...")
version = sys.version_info
print("    Python {}.{}.{}".format(version.major, version.minor, version.micro))
if version.major < 3 or (version.major == 3 and version.minor < 8):
    print("[ERROR] 需要 Python 3.8+")
    input("按 Enter 退出...")
    sys.exit(1)
print("[OK] Python 版本满足要求\n")

# 步骤 2: 检查依赖
print("[*] 检查依赖包...")
required_packages = {
    'flask': 'Flask Web 框架',
    'easyocr': 'EasyOCR',
    'fitz': 'PyMuPDF',
    'cv2': 'OpenCV',
    'numpy': 'NumPy',
}

missing = []
for pkg, name in required_packages.items():
    try:
        __import__(pkg)
        print("    ✓ {} (已安装)".format(name))
    except ImportError:
        print("    ✗ {} (缺失)".format(name))
        missing.append(pkg)

if missing:
    print("\n[!] 检测到缺失的依赖包:")
    for pkg in missing:
        print("    - {}".format(pkg))

    print("\n[*] 尝试自动安装...")
    import subprocess
    try:
        result = subprocess.run(
            [sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'],
            cwd=os.path.dirname(__file__)
        )
        if result.returncode != 0:
            print("[ERROR] 依赖安装失败")
            print("\n手动安装方法:")
            print("  pip install -r requirements.txt")
            input("按 Enter 退出...")
            sys.exit(1)
    except Exception as e:
        print("[ERROR] {}".format(e))
        input("按 Enter 退出...")
        sys.exit(1)

print("[OK] 所有依赖已就绪\n")

# 步骤 3: 启动 Flask 应用
print("[*] 启动 Flask 应用...")
print("="*70)
print("[*] 访问地址: http://localhost:5000")
print("[*] 首次启动会下载 ~200MB OCR 模型，请耐心等待 1-2 分钟")
print("[*] 按 Ctrl+C 停止应用")
print("="*70 + "\n")

try:
    # 导入并运行应用
    from app import app
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=False,
        use_reloader=False
    )
except Exception as e:
    print("\n[ERROR] 应用启动失败!")
    print("[ERROR] {}".format(e))
    import traceback
    traceback.print_exc()
    input("\n按 Enter 退出...")
    sys.exit(1)
