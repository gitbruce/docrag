import os
import zipfile
import subprocess
from pathlib import Path
from typing import List

def convert_docx_to_pdf(docx_path: Path, output_dir: Path) -> Path:
    """
    通用 PDF 转换器。优先尝试 soffice (LibreOffice), 失败则提示。
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    pdf_path = output_dir / (docx_path.stem + ".pdf")

    # Windows 优先使用 docx2pdf，Linux/Mac 使用 LibreOffice
    if os.name == 'nt':  # Windows
        try:
            from docx2pdf import convert
            print(f"[Utils] 正在使用 docx2pdf 转换: {docx_path.name} ...")
            convert(str(docx_path), str(pdf_path))
            if pdf_path.exists():
                return pdf_path
        except ImportError:
            print("[Utils] docx2pdf 未安装，尝试使用 LibreOffice...")
        except Exception as e:
            print(f"[Utils] docx2pdf 转换失败: {e}")

    # 回退到 LibreOffice (Linux/Mac 或 Windows 下 LibreOffice)
    cmd = [
        "soffice", "--headless", "--convert-to", "pdf",
        str(docx_path), "--outdir", str(output_dir)
    ]

    print(f"[Utils] 正在使用 LibreOffice 转换: {docx_path.name} ...")
    try:
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if pdf_path.exists():
            return pdf_path
    except Exception as e:
        print(f"[Utils] LibreOffice 转换失败: {e}")

    return None

def extract_images_from_docx(docx_path: Path, output_dir: Path) -> List[Path]:
    """
    从 DOCX (ZIP) 中暴力解压原始图片。
    这是获取流程图最清晰的方式，比任何解析库都靠谱。
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    image_paths = []

    print(f"[Utils] 正在解压图片: {docx_path.name} ...")
    try:
        with zipfile.ZipFile(docx_path) as zf:
            for name in zf.namelist():
                if name.startswith("word/media/"):
                    # 过滤常见图片格式
                    if any(name.lower().endswith(ext) for ext in ['.png', '.jpg', '.jpeg', '.gif', '.bmp', '.svg']):
                        target_file = output_dir / Path(name).name
                        with zf.open(name) as src, open(target_file, "wb") as dst:
                            dst.write(src.read())
                        image_paths.append(target_file)
    except Exception as e:
        print(f"[Utils] 解压图片失败: {e}")

    print(f"[Utils] 共提取 {len(image_paths)} 张图片")
    return image_paths

def clean_temp_directory(temp_dir: Path):
    """清理临时目录"""
    if temp_dir.exists():
        import shutil
        try:
            shutil.rmtree(temp_dir)
            print(f"[Utils] 已清理临时目录: {temp_dir}")
        except Exception as e:
            print(f"[Utils] 清理临时目录失败: {e}")