#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
12306 火车票重命名工具 - Flask Web 版
支持在线上传、OCR 识别、自动重命名、批量下载
"""

import os
import sys
import io
import re
import logging
import zipfile
import shutil
import tempfile
from pathlib import Path
from datetime import datetime

# UTF-8 输出编码
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Flask 应用
from flask import Flask, render_template, request, send_file, jsonify

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB 上传限制
app.config['UPLOAD_FOLDER'] = tempfile.gettempdir()

# OCR 依赖
import easyocr
import fitz
import cv2
import numpy as np

# 全局 OCR Reader（启动时初始化一次）
print("\n" + "="*70)
print("12306 火车票重命名工具 - Flask Web 版")
print("="*70)
print("\n[*] 初始化 OCR 模型（第一次启动可能需要 1-2 分钟）...")

try:
    OCR_LANGUAGES = ['ch_sim', 'en']
    USE_GPU = False
    reader = easyocr.Reader(OCR_LANGUAGES, gpu=USE_GPU, verbose=False)
    print("[OK] OCR 模型已加载\n")
except Exception as e:
    print("[ERROR] OCR 初始化失败: {}\n".format(e))
    reader = None


def extract_info(text_list):
    """
    从 OCR 文本列表中提取：日期、出发站、到达站、价格
    复制自原始 main.py 的 extract_info 函数
    """
    text = '\n'.join(text_list)
    logger.info("OCR Output:\n{}".format(text))

    # 提取日期
    date = None
    dates = re.findall(r'(\d{4})年(\d{2})月(\d{2})', text)
    if dates:
        y, m, d = dates[1] if len(dates) >= 2 else dates[0]
        try:
            if 1 <= int(m) <= 12 and 1 <= int(d) <= 31:
                date = "{}-{}-{}".format(y, m, d)
        except:
            pass

    # 提取车站
    stations = re.findall(r'[\u4e00-\u9fa5]{2,10}站', text)
    exclude = ['发票', '客票', '电子', '铁路', '车站']
    stations = [s for s in stations if not any(k in s for k in exclude)]

    dep, arr = None, None
    if len(stations) >= 2:
        dep = stations[0].replace('站', '')
        arr = stations[1].replace('站', '')

    # 提取价格
    price = None
    patterns = [
        (r'票价[：:\s]+(\d+\.?\d*)', 'ticket_price_label'),
        (r'[¥￥]\s*(\d+\.?\d*)', 'currency_symbol'),
        (r'金额[：:]\s*(\d+\.?\d*)', 'amount_label'),
        (r'应付[：:]\s*(\d+\.?\d*)', 'payable_label'),
        (r'合计[：:]\s*(\d+\.?\d*)', 'total_label'),
        (r'(\d+\.?\d*)\s*元', 'with_yuan'),
        (r'￥\s*(\d+\.?\d*)', 'rmb_symbol'),
        (r'¥\s*(\d+\.?\d*)', 'yen_symbol'),
        (r'(\d{1,3}(?:,\d{3})*\.?\d*)', 'comma_number'),
    ]

    for pat, label in patterns:
        matches = re.findall(pat, text)
        if matches:
            valid_prices = []
            for price_str in matches:
                price_str_clean = price_str.replace(',', '')
                try:
                    price_val = float(price_str_clean)
                    if 5 <= price_val <= 10000:
                        valid_prices.append(price_str_clean)
                except:
                    continue

            if valid_prices:
                decimal_prices = [p for p in valid_prices if '.' in p]
                if decimal_prices:
                    price = decimal_prices[-1]
                else:
                    price = valid_prices[-1]
                logger.info("Price found with pattern '{}' ({}): {}".format(pat, label, price))
                break

    return date, dep, arr, price


def process_pdf(path, output_dir):
    """
    处理 PDF 文件，提取并重命名
    复制自原始 main.py 的 process_pdf 函数
    """
    try:
        doc = fitz.open(str(path))
        if len(doc) == 0:
            return None, False

        pix = doc[0].get_pixmap(matrix=fitz.Matrix(2, 2))
        img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
        if pix.n == 3:
            img = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)
        elif pix.n == 4:
            img = cv2.cvtColor(img, cv2.COLOR_RGBA2BGR)
        doc.close()

        if img is None or img.size == 0:
            return None, False

        results = reader.readtext(img, detail=0)
        if not results:
            return None, False

        date, dep, arr, price = extract_info(results)
        if not date or not dep or not arr:
            return None, False

        if price:
            price_display = "{}元".format(price)
        else:
            price_display = "待定"

        name = "{}_{}_{}_{}.pdf".format(date, dep, arr, price_display)
        out = Path(output_dir) / name
        n = 1
        while out.exists():
            out = Path(output_dir) / "{}_{}_{}_{}_{}.pdf".format(date, dep, arr, price_display, n)
            n += 1

        shutil.copy2(path, out)
        logger.info("Renamed: {} -> {}".format(path.name, out.name))
        return out.name, True

    except Exception as e:
        logger.error("Error processing PDF {}: {}".format(path.name, e))
        return None, False


def process_image(path, output_dir):
    """
    处理图片文件，提取并重命名
    复制自原始 main.py 的 process_image 函数
    """
    try:
        img = cv2.imread(str(path))
        if img is None or img.size == 0:
            return None, False

        results = reader.readtext(img, detail=0)
        if not results:
            return None, False

        date, dep, arr, price = extract_info(results)
        if not date or not dep or not arr:
            return None, False

        if price:
            price_display = "{}元".format(price)
        else:
            price_display = "待定"

        ext = path.suffix
        name = "{}_{}_{}_{}{}".format(date, dep, arr, price_display, ext)
        out = Path(output_dir) / name
        n = 1
        while out.exists():
            out = Path(output_dir) / "{}_{}_{}_{}_{}{}".format(date, dep, arr, price_display, n, ext)
            n += 1

        shutil.copy2(path, out)
        logger.info("Renamed: {} -> {}".format(path.name, out.name))
        return out.name, True

    except Exception as e:
        logger.error("Error processing image {}: {}".format(path.name, e))
        return None, False


@app.route('/')
def index():
    """主页：上传表单"""
    return render_template('index.html')


@app.route('/upload', methods=['POST'])
def upload():
    """
    处理文件上传、OCR 识别、重命名
    所有文件转成 PDF，返回 PDF 文件列表（无需 ZIP 打包）
    """
    if not reader:
        return jsonify({'error': 'OCR 模型未加载'}), 500

    if 'files' not in request.files or len(request.files.getlist('files')) == 0:
        return jsonify({'error': '未选择文件'}), 400

    # 创建临时工作目录
    work_dir = tempfile.mkdtemp(prefix='train_renamer_')
    input_dir = Path(work_dir) / 'input'
    output_dir = Path(work_dir) / 'output'
    input_dir.mkdir()
    output_dir.mkdir()

    try:
        # 步骤 1: 提取 ZIP 并收集所有文件
        all_files = []
        results = []

        for file in request.files.getlist('files'):
            if not file.filename:
                continue

            temp_path = input_dir / file.filename
            file.save(str(temp_path))
            logger.info("Uploaded: {}".format(file.filename))

            # 如果是 ZIP，自动解压
            if temp_path.suffix.lower() == '.zip':
                try:
                    with zipfile.ZipFile(temp_path, 'r') as z:
                        z.extractall(input_dir)
                    logger.info("Extracted ZIP: {}".format(file.filename))
                    temp_path.unlink()
                    continue
                except Exception as e:
                    logger.error("Failed to extract ZIP {}: {}".format(file.filename, e))
                    results.append({
                        'filename': file.filename,
                        'status': 'error',
                        'message': 'ZIP 解压失败: {}'.format(e)
                    })
                    continue

            all_files.append(temp_path)

        # 步骤 2: 查找所有 PDF 和图片
        pdfs = sorted(input_dir.glob("*.pdf"))
        imgs = []
        for ext in ['.jpg', '.jpeg', '.png', '.bmp', '.gif', '.tiff']:
            imgs.extend(input_dir.glob("*" + ext))
            imgs.extend(input_dir.glob("*" + ext.upper()))

        all_files = list(set(all_files + pdfs + list(set(imgs))))

        if not all_files:
            return jsonify({'error': '未找到可处理的文件（需要 PDF、ZIP 或图片）'}), 400

        # 步骤 3: 处理文件
        logger.info("Processing {} files...".format(len(all_files)))
        success_count = 0
        failed_list = []
        pdf_files = []  # 存储 PDF 文件数据

        for file_path in all_files:
            if not file_path.exists():
                continue

            new_name = None
            success = False

            if file_path.suffix.lower() == '.pdf':
                new_name, success = process_pdf(file_path, output_dir)
            else:
                new_name, success = process_image(file_path, output_dir)

            if success:
                success_count += 1
                output_file_path = output_dir / new_name
                # 转换为 PDF（如果是图片）
                pdf_path = convert_to_pdf(output_file_path, output_dir)

                # 读取 PDF 文件数据
                with open(pdf_path, 'rb') as f:
                    pdf_data = f.read()
                    pdf_files.append({
                        'filename': pdf_path.name,
                        'data': pdf_data.hex()
                    })

                results.append({
                    'filename': file_path.name,
                    'status': 'success',
                    'newname': pdf_path.name
                })
            else:
                failed_list.append(file_path.name)
                results.append({
                    'filename': file_path.name,
                    'status': 'failed',
                    'message': '无法识别信息'
                })

        # 步骤 4: 清理临时目录
        if success_count == 0:
            shutil.rmtree(work_dir)
            return jsonify({
                'error': '无文件成功处理',
                'details': results
            }), 400

        shutil.rmtree(work_dir)

        # 返回处理结果和 PDF 文件列表
        logger.info("Processed {} files successfully".format(success_count))
        return {
            'success': True,
            'processed': success_count,
            'failed': len(failed_list),
            'files': pdf_files,
            'results': results
        }

    except Exception as e:
        logger.error("Upload error: {}".format(e))
        if Path(work_dir).exists():
            shutil.rmtree(work_dir)
        return jsonify({'error': '处理出错: {}'.format(e)}), 500


def convert_to_pdf(file_path, output_dir):
    """
    将图片文件转换为 PDF
    如果已经是 PDF，直接返回路径
    """
    if file_path.suffix.lower() == '.pdf':
        return file_path

    try:
        img = cv2.imread(str(file_path))
        if img is None:
            return file_path

        # 使用 PyMuPDF 创建 PDF
        pdf_path = file_path.with_suffix('.pdf')
        doc = fitz.open()
        pix = fitz.Pixmap(fitz.csRGB, fitz.Matrix(1, 1), np.ascontiguousarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)))
        doc.insert_image(fitz.Rect(0, 0, pix.width, pix.height), pixmap=pix)
        doc.save(str(pdf_path))
        doc.close()

        # 删除原始图片
        file_path.unlink()
        return pdf_path
    except Exception as e:
        logger.error("Failed to convert to PDF: {}".format(e))
        return file_path


@app.route('/download', methods=['POST'])
def download():
    """
    下载单个 PDF 文件
    """
    try:
        data = request.get_json()
        pdf_hex = data.get('pdf_data')
        filename = data.get('filename', '火车票.pdf')

        if not pdf_hex:
            return jsonify({'error': '缺少文件数据'}), 400

        # 从十六进制恢复二进制
        pdf_data = bytes.fromhex(pdf_hex)

        # 创建临时文件
        temp_pdf = tempfile.NamedTemporaryFile(delete=False, suffix='.pdf')
        temp_pdf.write(pdf_data)
        temp_pdf.close()

        # 返回 PDF 文件
        return send_file(
            temp_pdf.name,
            mimetype='application/pdf',
            as_attachment=True,
            download_name=filename
        )

    except Exception as e:
        logger.error("Download error: {}".format(e))
        return jsonify({'error': '下载失败: {}'.format(e)}), 500


if __name__ == '__main__':
    # 云端环境变量 PORT
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
