#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
火车票网页版部署检查脚本
验证所有必要文件和配置
"""

import sys
import os
import io
from pathlib import Path

# 强制 UTF-8 输出
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

def check_deployment():
    """检查部署文件完整性"""

    print("\n" + "="*70)
    print("火车票网页版 - 部署检查")
    print("="*70 + "\n")

    project_dir = Path(__file__).parent

    # 检查列表
    required_files = {
        'app.py': '✓ Flask 主应用',
        'templates/index.html': '✓ Web 前端',
        'requirements.txt': '✓ Python 依赖',
        'Procfile': '✓ 云端启动配置',
        '.gitignore': '✓ Git 忽略',
        'README.md': '✓ GitHub 文档',
        '部署说明.txt': '✓ 中文部署说明',
    }

    print("[*] 检查文件完整性...\n")

    all_ok = True
    for filename, description in required_files.items():
        filepath = project_dir / filename
        if filepath.exists():
            size = filepath.stat().st_size
            print("  {} {} ({:.1f} KB)".format(
                "✓", description, size / 1024
            ))
        else:
            print("  ✗ {} - 文件缺失！".format(description))
            all_ok = False

    print()

    # 检查关键内容
    print("[*] 检查文件内容...\n")

    checks = {
        'app.py': ['@app.route', 'def extract_info', 'easyocr.Reader'],
        'templates/index.html': ['fetch(\'/upload\'', 'draggable', 'dragover'],
        'requirements.txt': ['flask', 'easyocr', 'PyMuPDF'],
        'Procfile': ['gunicorn', 'app:app'],
    }

    for filename, keywords in checks.items():
        filepath = project_dir / filename
        if not filepath.exists():
            print("  ✗ {} - 文件缺失".format(filename))
            all_ok = False
            continue

        content = filepath.read_text(encoding='utf-8', errors='ignore')
        found = sum(1 for kw in keywords if kw in content)
        total = len(keywords)

        status = "✓" if found == total else "⚠"
        print("  {} {} - {}/{}".format(status, filename, found, total))

        if found < total:
            missing = [kw for kw in keywords if kw not in content]
            for kw in missing:
                print("     - 缺少: {}".format(kw))

    print()

    # 检查目录结构
    print("[*] 检查目录结构...\n")

    templates_dir = project_dir / 'templates'
    if templates_dir.exists() and templates_dir.is_dir():
        print("  ✓ templates/ 目录存在")
        html_files = list(templates_dir.glob('*.html'))
        print("     - HTML 文件: {} 个".format(len(html_files)))
    else:
        print("  ✗ templates/ 目录缺失")
        all_ok = False

    print()

    # 总结
    print("="*70)
    if all_ok:
        print("[✓] 部署检查完成 - 所有文件就绪！")
        print("\n[*] 后续步骤：")
        print("    1. 本地测试: python app.py")
        print("    2. 提交到 GitHub")
        print("    3. Render 连接仓库并部署")
    else:
        print("[✗] 部署检查失败 - 请修复上述问题")
        sys.exit(1)

    print("="*70 + "\n")

if __name__ == '__main__':
    try:
        check_deployment()
    except Exception as e:
        print("[ERROR] {}".format(e))
        sys.exit(1)
