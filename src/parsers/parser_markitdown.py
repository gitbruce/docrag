from markitdown import MarkItDown
from pathlib import Path
from src.utils import extract_images_from_docx
from src.llm_client import LocalLLM
import shutil

def parse(docx_path: Path, temp_dir: Path) -> str:
    """
    MarkItDown 解析器 + 增强的图片分析
    """
    print("[MarkItDown] 开始解析...")
    llm = LocalLLM()
    md_tool = MarkItDown()

    # 1. 基础文本与表格转换
    result = md_tool.convert(str(docx_path))
    base_md = result.text_content

    # 2. 增强图片解析 (因为 MarkItDown 本身不擅长描述图片)
    # 我们手动提取图片并追加描述
    if temp_dir.exists():
        shutil.rmtree(temp_dir)
    img_dir = temp_dir / "images"

    images = extract_images_from_docx(docx_path, img_dir)

    image_descriptions = "\n\n--- \n## 补充：图片视觉分析\n"
    for img_path in images:
        desc = llm.describe_flow_image(img_path)
        image_descriptions += desc

    return base_md + image_descriptions