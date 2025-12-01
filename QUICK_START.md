# 🚀 快速开始指南

## 前置要求

- Python 3.10+
- Windows PowerShell
- Ollama 本地服务

## 一键启动

```powershell
# 1. 克隆/进入项目目录
cd D:\src\py\docrag

# 2. 创建虚拟环境
python -m venv venv
.\venv\Scripts\Activate.ps1

# 3. 安装依赖
pip install -r requirements.txt

# 4. 配置环境变量
Copy-Item .env.example .env

# 5. 启动 Ollama 服务
ollama serve

# 6. 下载模型 (新终端)
ollama pull qwen2.5:8b
ollama pull qwen2.5-vl:8b

# 7. 放置测试文档
# 将你的 .docx 文件放入 data/ 目录

# 8. 运行解析 (推荐)
python main.py --method all --file your_document.docx
```

## 查看结果

解析完成后，查看 `outputs/` 目录:
- `result_docling.md` - Docling 解析结果
- `result_markitdown.md` - MarkItDown 解析结果
- `result_surya_pdftable.md` - Surya+PdfTable 解析结果
- `result_omniparse.md` - OmniParse 解析结果

## RAG 评测

```powershell
python -m src.rag.simple_qa
```

## 问题排查

1. **依赖安装失败**: 使用 `pip install --only-binary=all -r requirements.txt`
2. **Ollama 连接失败**: 检查 `http://localhost:11434` 是否可访问
3. **PDF 转换失败**: 确保已安装 Microsoft Word 或 LibreOffice

详细文档请参考 [README_V3.md](README_V3.md)