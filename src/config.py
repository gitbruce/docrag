import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / 'data'
OUTPUT_DIR = BASE_DIR / 'outputs'

# 确保目录存在
OUTPUT_DIR.mkdir(exist_ok=True)

# LLM 配置
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
TEXT_MODEL = os.getenv("TEXT_MODEL", "qwen2.5:8b")
VISION_MODEL = os.getenv("VISION_MODEL", "qwen2.5-vl:8b")

# OmniParse 配置
OMNIPARSE_URL = os.getenv("OMNIPARSE_URL", "http://localhost:8000/parse")