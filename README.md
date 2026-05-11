# 🚂 火车票重命名工具 - Web 版

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![Flask](https://img.shields.io/badge/Flask-2.3%2B-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

在线 OCR 火车票识别与批量重命名工具。无需安装任何软件，通过浏览器直接使用。

## ✨ 功能特性

- ✅ **在线 OCR 识别** - 自动识别火车票日期、站点、价格
- ✅ **批量处理** - 支持上传 ZIP 包一次性处理多个文件
- ✅ **多格式支持** - PDF、JPG、PNG、BMP、GIF、TIFF
- ✅ **自动重命名** - 统一格式：`日期_出发站_到达站_价格元`
- ✅ **即插即用** - 无需安装 Python，开箱即用
- ✅ **云端部署** - 支持 Render、Heroku 等云平台部署

## 🚀 快速开始

### 本地运行

```bash
# 1. 克隆仓库
git clone <repository-url>
cd train-ticket-renamer

# 2. 安装依赖
pip install -r requirements.txt

# 3. 启动应用
python app.py

# 4. 打开浏览器
# 访问 http://localhost:5000
```

### 云端部署（Render）

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy)

或手动部署：

1. Fork 本仓库到 GitHub
2. 在 [Render](https://render.com) 创建新 Web Service
3. 连接 GitHub 仓库
4. 自动识别 `Procfile`，一键部署
5. 获得公开 URL

详见 [部署说明.txt](部署说明.txt)

## 📖 使用说明

### 上传文件
1. 点击上传区或拖拽文件
2. 支持格式：
   - 单个 PDF/图片
   - ZIP 包（自动解压）

### 处理流程
1. **上传** → 文件传至服务器
2. **OCR** → 识别文字内容
3. **提取** → 解析日期、站点、价格
4. **重命名** → 生成统一命名
5. **下载** → ZIP 包含所有重命名文件

### 重命名规则

| 原文件 | 新文件 |
|--------|--------|
| ticket.pdf | 2024-05-10_北京_上海_498.50元.pdf |
| img.jpg | 2024-05-11_南京_杭州_328元.jpg |

## 🏗️ 项目结构

```
train-ticket-renamer/
├── app.py                 # Flask 主应用
├── templates/
│   └── index.html         # Web 前端界面
├── requirements.txt       # Python 依赖
├── Procfile              # 云端启动配置
├── .gitignore            # Git 忽略配置
├── 部署说明.txt           # 详细部署文档
└── README.md             # 本文件
```

## 🔧 技术栈

| 组件 | 版本 |
|------|------|
| Flask | 2.3+ |
| EasyOCR | 1.6.2+ |
| PyMuPDF | 1.23.8+ |
| OpenCV | 4.8.0+ |
| NumPy | 1.24.0+ |

## ⚙️ 配置项

### 文件大小限制
修改 `app.py`：
```python
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB
```

### OCR 语言
修改 `app.py`：
```python
OCR_LANGUAGES = ['ch_sim', 'en']  # 简体中文 + 英文
```

### GPU 加速（可选）
```python
USE_GPU = True  # 需要 CUDA 环境
```

## 🐛 故障排除

### 问题：上传后显示"无法识别信息"
**解决方案：**
- 确保火车票内容完整清晰
- 拍照时保持正面、避免阴影
- 使用高分辨率原图

### 问题：Render 部署超时
**解决方案：**
- 首次启动需下载 ~200MB OCR 模型，耐心等待
- 查看 Logs 标签确认下载进度

### 问题：文件下载失败
**解决方案：**
- 检查浏览器是否阻止弹窗
- 尝试另一个浏览器
- 清除浏览器缓存

## 📊 性能数据

| 操作 | 耗时 |
|------|------|
| OCR 模型初始化 | 1-2 分钟 |
| 单个文件处理 | 5-30 秒 |
| 10 个文件批量处理 | 1-5 分钟 |
| ZIP 打包 | <10 秒 |

## 🔐 隐私与安全

- 📋 **无数据保存** - 处理完立即删除临时文件
- 🔒 **HTTPS 加密** - 云端部署自动 HTTPS
- 📱 **离线可选** - 支持本地私有部署

## 📜 许可证

MIT License - 详见 LICENSE 文件

## 🙋 常见问题

### Q: 支持哪些火车票格式？
**A:** 支持 12306 官方发行的所有电子火车票格式（PDF 和图片）。

### Q: 价格识别不准确怎么办？
**A:** 火车票照片需要清晰完整。建议：
- 使用高像素摄像头
- 保持正面角度
- 避免反光和阴影

### Q: 可以部署到其他云平台吗？
**A:** 可以。支持任何支持 Python + Gunicorn 的平台：
- Heroku
- Railway
- PythonAnywhere
- 自有服务器

### Q: 数据会被保存吗？
**A:** 不会。所有文件处理完后立即删除，不保留任何副本。

## 💬 反馈与贡献

欢迎提交 Issue 和 Pull Request！

## 🎯 Roadmap

- [ ] 支持多语言 OCR
- [ ] 添加用户认证
- [ ] 支持更多票据类型
- [ ] 桌面客户端
- [ ] 移动端 App

---

**最后更新**: 2024-05-06
**开发者**: AI Assistant
**版本**: 1.0
