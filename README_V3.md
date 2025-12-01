# Document RAG Parser Project V3

一个基于多种文档解析工具的 RAG (Retrieval-Augmented Generation) 解析器项目，支持 Word 文档、表格、流程图的智能解析。**V3 版本整合了 V2 的模块化架构和 V1 的工程鲁棒性**。

## 🎯 V3 版本特性

- 🚀 **策略模式架构**: 灵活的模块化设计，易于扩展和维护
- 🧠 **AI 驱动**: 使用 Qwen2.5 模型进行文本摘要和图像理解
- 📊 **智能表格识别**: 精确提取和转换文档中的表格数据
- 🔄 **流程图深度解析**: 通过视觉语言模型理解复杂的流程图和架构图
- 📁 **双重图片处理**: 结合解析器内置图片提取 + 原始文件解压
- 🔄 **全量对比模式**: 一键运行所有解析器进行效果对比
- 📄 **多格式支持**: Word (.docx) 和 PDF 文件解析

## 📁 项目结构 (V3)

```
rag_parser_project/
├── data/                    # 输入文件目录
├── outputs/                 # 输出 Markdown 结果
├── src/
│   ├── config.py           # 环境变量配置支持
│   ├── llm_client.py       # 增强的 LLM 客户端 (支持流程图分析)
│   ├── utils.py            # 高级工具 (PDF转换、图片解压、清理)
│   ├── parsers/            # 策略层解析器
│   │   ├── parser_markitdown.py     # 方案 A: 微软 MarkItDown
│   │   ├── parser_docling.py        # 方案 B: IBM Docling (推荐)
│   │   ├── parser_surya_pdftable.py # 方案 C: V1 全量逻辑
│   │   └── parser_omniparse.py      # 方案 D: OmniParse API
│   └── rag/                  # RAG 扩展层
│       └── simple_qa.py      # 简单的 RAG 评测脚本
├── main.py                 # 主程序 (支持 --method all)
├── requirements.txt        # Windows 优化的依赖列表
├── .env.example           # 环境变量模板
└── README.md              # 使用说明
```

## 🔧 安装环境 (Windows + PowerShell)

1. **Python 环境**: 建议使用 Python 3.10+ 的干净虚拟环境

```powershell
# 创建虚拟环境
python -m venv venv
.\venv\Scripts\Activate.ps1

# 安装依赖
pip install -r requirements.txt
```

2. **配置环境变量**

```powershell
# 复制环境变量模板
Copy-Item .env.example .env

# 编辑 .env 文件，根据实际情况修改配置
```

3. **Ollama 设置**: 确保本地已安装并运行 Ollama

```powershell
# 下载所需模型
ollama pull qwen2.5:8b        # 文本处理模型
ollama pull qwen2.5-vl:8b     # 视觉理解模型
ollama serve                  # 启动 Ollama 服务
```

4. **Windows 特殊设置**
   - **Word 转 PDF**: 安装 Microsoft Word (推荐)
   - **备选方案**: 安装 LibreOffice
   - **开发工具**: 安装 Visual Studio Build Tools (用于编译某些包)

## 🚀 使用方法

### 基本用法

```powershell
# 使用 Docling 解析器 (推荐)
python main.py --method docling --file your_document.docx

# 使用 MarkItDown 解析器
python main.py --method markitdown --file your_document.docx

# V1 全量逻辑 (Surya + PdfTable + 图片解压)
python main.py --method surya_pdftable --file your_document.docx

# 使用 OmniParse API
python main.py --method omniparse --file your_document.docx

# 🆕 全量对比模式
python main.py --method all --file your_document.docx
```

### RAG 评测

```powershell
# 运行 RAG 评测脚本
python -m src.rag.simple_qa
```

### 解析器特点对比

| 解析器 | 适用场景 | 优势 | 注意事项 |
|--------|----------|------|----------|
| **Docling** | 综合解析 | 表格识别最佳，双重图片处理 | **V3 推荐** |
| **MarkItDown** | 快速解析 | 速度快，原生支持 Word | 增强图片分析 |
| **Surya_PdfTable** | V1 完整逻辑 | OCR + 表格 + 图片解压全流程 | 依赖较重 |
| **OmniParse** | API 服务 | 外部服务调用 | 需要部署服务 |

## 🧠 核心技术架构

### 1. V3 策略模式
- **主程序**: 负责任务调度和结果管理
- **策略模块**: 每个解析器独立的实现
- **统一接口**: `parse(docx_path: Path, temp_dir: Path) -> str`

### 2. 双重图片处理 (V3 新特性)
```python
# 方法1: 解析器内置图片处理 (Docling, MarkItDown)
doc_images = doc.images

# 方法2: 原始文件暴力解压 (所有解析器都可用)
extracted_images = extract_images_from_docx(docx_path, temp_dir)
```

### 3. 增强的流程图分析
```python
# V1 的专业提示词 + V2 的模块化封装
desc = llm.describe_flow_image(image_path, language="zh")
```

### 4. 智能工具链
- **PDF 转换**: Windows (docx2pdf) + Linux/Mac (LibreOffice)
- **图片解压**: ZIP 暴力提取，获取最清晰图片
- **临时管理**: 自动清理临时目录和文件

## ⚙️ 配置说明

### 环境变量 (`.env`)

```bash
# LLM 配置
OLLAMA_BASE_URL=http://localhost:11434
TEXT_MODEL=qwen2.5:8b
VISION_MODEL=qwen2.5-vl:8b

# OmniParse 配置
OMNIPARSE_URL=http://localhost:8000/parse

# 可选自定义路径
# DATA_DIR=./data
# OUTPUT_DIR=./outputs
```

### 解析器特有配置

#### Surya + PdfTable 需要的命令行工具
```bash
# 需要额外安装 (可选)
pip install surya-cli
pip install pdftable-cli
```

#### OmniParse 服务
```bash
# 需要本地部署 OmniParse Docker 服务
docker run -p 8000:8000 omniparse/omniparse
```

## 📊 输出格式

所有解析器都会输出标准的 Markdown 文件，包含:

- 📝 **结构化文档内容**: 保持原文档层次结构
- 📊 **智能表格转换**: 转换为 Markdown 表格格式
- 🔄 **流程图深度解析**: 有序列表 + 嵌套分支描述
- 🧠 **AI 生成图片描述**: 专业的技术文档分析
- ⏱️ **处理时间统计**: 每个解析器的执行时间

## 🔍 V3 vs V2 vs V1 对比

| 特性 | V1 | V2 | V3 |
|------|----|----|----|
| 架构 | 单体脚本 | 模块化 | **策略模式 + 模块化** |
| 图片处理 | ZIP 解压 | 解析器内置 | **双重处理** |
| PDF 转换 | 硬编码 | 简单封装 | **智能回退** |
| 流程图分析 | 专业提示词 | 基础版本 | **增强版专业提示词** |
| 对比测试 | 手动 | 单个测试 | **一键全量对比** |
| 扩展性 | 低 | 中 | **高** |
| Windows 支持 | 有限 | 部分 | **完整支持** |

## 🛠️ 故障排除

### Windows 常见问题

1. **PowerShell 执行策略**
   ```powershell
   Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
   ```

2. **依赖编译失败**
   ```powershell
   # 安装 Visual Studio Build Tools
   # 或使用预编译包
   pip install --only-binary=all -r requirements.txt
   ```

3. **Ollama 连接失败**
   ```powershell
   # 检查服务状态
   Test-NetConnection -ComputerName localhost -Port 11434

   # 重启 Ollama
   ollama serve
   ```

4. **PDF 转换失败**
   - 安装 Microsoft Word (推荐)
   - 或安装 LibreOffice: `winget install LibreOffice.LibreOffice`

5. **Surya 依赖问题**
   ```powershell
   # 使用 CUDA 版本 (如果有 GPU)
   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
   ```

## 🔧 开发和扩展

### 添加新的解析器

1. 在 `src/parsers/` 目录创建新文件 `parser_newmethod.py`
2. 实现统一接口:
   ```python
   def parse(docx_path: Path, temp_dir: Path) -> str:
       # 你的解析逻辑
       return markdown_content
   ```
3. 在 `main.py` 中注册:
   ```python
   strategies = {
       # ...现有解析器...
       'newmethod': parser_newmethod,
   }
   ```

### 自定义 LLM 提示词

修改 `src/llm_client.py` 中的提示词模板:
```python
# 针对 Flowchart 的专业提示词
if language == "zh":
    prompt = (
        "你是一名技术文档工程师。分析这张流程图或架构图：\n"
        "1. 请用 **Markdown 有序列表** 逐步描述图中的流程步骤；\n"
        # ...你的自定义提示词...
    )
```

### RAG 扩展开发

在 `src/rag/` 目录下添加新模块:
```python
# advanced_qa.py
def advanced_evaluation():
    # 高级 RAG 评测逻辑
    pass
```

## 📝 示例输出

```markdown
# Docling 解析结果: document.docx

## 1. 文档核心内容
[Docling 提取的结构化文本和表格...]

## 2. Docling 内置图片分析
> [图片/流程图解析 - image1.png]:
> 1. 用户输入数据
> 2. 系统验证数据格式
> 3. 如果验证通过，则进行数据处理；否则返回错误信息
> 4. 生成处理结果并返回给用户

## 3. 原始图片深度解析 (Qwen-VL)
> [图片/流程图解析 - flowchart.png]:
> 这是一个典型的数据处理流程图，包含以下步骤...
```

## 📄 许可证

本项目采用 MIT 许可证。

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

1. Fork 项目
2. 创建特性分支
3. 提交更改
4. 推送到分支
5. 创建 Pull Request