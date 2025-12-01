from docling.document_converter import DocumentConverter
from pathlib import Path
from src.utils import extract_images_from_docx
from src.llm_client import LocalLLM
from PIL import Image
from io import BytesIO

def parse(docx_path: Path, temp_dir: Path) -> str:
    """
    Docling 解析器：最均衡的解决方案，同时处理文本、表格、图片
    """
    print("[Docling] 启动 Docling 解析...")
    llm = LocalLLM()
    converter = DocumentConverter()

    # 1. 转换文档
    doc_result = converter.convert(str(docx_path))
    doc = doc_result.document

    final_markdown = []

    # 2. 获取基础 Markdown（Docling 对表格和结构化内容支持很好）
    base_md = doc.export_to_markdown()
    final_markdown.append(f"# Docling 解析结果: {docx_path.name}\n\n")
    final_markdown.append(base_md)

    # 3. 增强图片处理 - 双重保险
    # 3a. 使用 Docling 内置的图片对象
    if hasattr(doc, 'images') and doc.images:
        final_markdown.append("\n\n--- \n## Docling 内置图片分析\n")
        for i, image in enumerate(doc.images):
            try:
                img_byte_arr = BytesIO()
                image.image.save(img_byte_arr, format='PNG')
                img_bytes = img_byte_arr.getvalue()
                desc = llm.describe_image(img_bytes)
                final_markdown.append(f"\n### Docling 图片 {i+1}\n{desc}\n")
            except Exception as e:
                print(f"[Docling] 图片 {i+1} 处理失败: {e}")

    # 3b. 从原始 DOCX 解压图片并用 VLM 分析（更清晰）
    img_dir = temp_dir / "extracted_images"
    extracted_images = extract_images_from_docx(docx_path, img_dir)

    if extracted_images:
        final_markdown.append("\n\n--- \n## 原始图片深度解析 (Qwen-VL)\n")
        for img_path in extracted_images:
            desc = llm.describe_flow_image(img_path)
            final_markdown.append(desc)

    return "\n".join(final_markdown)