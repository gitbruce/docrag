import shutil
import json
import subprocess
from pathlib import Path
from src.utils import convert_docx_to_pdf, extract_images_from_docx
from src.llm_client import LocalLLM

def _run_cli_tool(cmd, desc):
    """辅助函数：运行命令行工具"""
    print(f"[SuryaParser] 运行 {desc}...")
    try:
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True
    except subprocess.CalledProcessError:
        print(f"[SuryaParser] ❌ {desc} 失败 (请检查是否安装对应工具)")
        return False

def parse(docx_path: Path, temp_dir: Path) -> str:
    """
    复刻 V1 逻辑：DOCX -> PDF -> Surya(OCR) + PdfTable(表格) + VLM(解压图片)
    """
    llm = LocalLLM()

    # 1. 准备工作目录
    if temp_dir.exists():
        shutil.rmtree(temp_dir)
    temp_dir.mkdir(parents=True)

    pdf_dir = temp_dir / "pdf"
    img_dir = temp_dir / "images"

    # 2. Docx -> PDF
    pdf_path = convert_docx_to_pdf(docx_path, pdf_dir)
    if not pdf_path:
        return "> 错误: PDF 转换失败，无法继续 Surya 解析。"

    final_md = [f"# Surya + PdfTable 解析结果: {docx_path.name}\n"]

    # 3. 运行 PdfTable (提取复杂表格)
    # 假设你安装了 pdftable 命令行工具
    pdftable_out = temp_dir / "pdftable"
    if _run_cli_tool(["pdftable", "--output_dir", str(pdftable_out), str(pdf_path)], "PdfTable"):
        html_files = list(pdftable_out.glob("*.html"))
        if html_files:
            table_html = html_files[0].read_text(encoding='utf-8')
            final_md.append("\n## 1. 提取的表格结构 (HTML)\n")
            final_md.append(table_html)

    # 4. 运行 Surya OCR (提取文本布局)
    # 假设你安装了 surya_ocr 命令行工具
    surya_out = temp_dir / "surya"
    if _run_cli_tool(["surya_ocr", str(pdf_path), "--output_dir", str(surya_out)], "Surya OCR"):
        results_path = surya_out / "results.json"
        if results_path.exists():
            data = json.loads(results_path.read_text(encoding='utf-8'))
            final_md.append("\n## 2. 提取的文本内容 (Surya OCR)\n")
            # 简单拼接逻辑，实际可优化
            for filename, pages in data.items():
                for page in pages:
                    for line in page.get('text_lines', []):
                        final_md.append(line['text'])
                    final_md.append("\n\n")

    # 5. 关键：解压原始图片并用 VLM 分析 (流程图处理)
    final_md.append("\n## 3. 流程图与图片深度解析 (Qwen-VL)\n")
    images = extract_images_from_docx(docx_path, img_dir)

    if not images:
        final_md.append("> 未在文档中发现图片文件。")

    for img_path in images:
        # 调用我们增强版的 llm_client
        desc = llm.describe_flow_image(img_path, language="zh")
        final_md.append(desc)

    return "\n".join(final_md)