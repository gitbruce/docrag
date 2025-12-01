import requests
import shutil
from pathlib import Path
from src.config import OMNIPARSE_URL
from src.utils import extract_images_from_docx
from src.llm_client import LocalLLM

def parse(docx_path: Path, temp_dir: Path) -> str:
    """
    OmniParse API 解析器 + 本地图片增强分析
    """
    print(f"[OmniParse] 调用 API: {OMNIPARSE_URL}")

    try:
        with open(docx_path, 'rb') as f:
            files = {'file': f}
            # OmniParse API 参数可能随版本变化，通常是 type='document'
            response = requests.post(OMNIPARSE_URL, files=files, timeout=60)

        if response.status_code == 200:
            # 假设返回 JSON 包含 markdown
            result_json = response.json()
            base_content = result_json.get('markdown', str(result_json))
        else:
            base_content = f"API Error: {response.status_code} - {response.text}"

    except Exception as e:
        base_content = f"OmniParse 连接失败: {e}"

    # 增强图片处理
    llm = LocalLLM()
    img_dir = temp_dir / "omniparse_images"

    if temp_dir.exists():
        shutil.rmtree(temp_dir)

    images = extract_images_from_docx(docx_path, img_dir)

    final_md = [f"# OmniParse 解析结果: {docx_path.name}\n\n"]
    final_md.append("## 1. API 解析内容\n")
    final_md.append(base_content)

    if images:
        final_md.append("\n\n--- \n## 2. 本地图片视觉增强 (Qwen-VL)\n")
        for img_path in images:
            desc = llm.describe_flow_image(img_path)
            final_md.append(desc)
    else:
        final_md.append("\n\n--- \n## 2. 图片分析\n> 未在文档中发现图片文件。")

    return "\n".join(final_md)