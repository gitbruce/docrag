import base64
from pathlib import Path
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage
from src.config import OLLAMA_BASE_URL, TEXT_MODEL, VISION_MODEL

class LocalLLM:
    def __init__(self):
        self.text_llm = ChatOllama(
            base_url=OLLAMA_BASE_URL, model=TEXT_MODEL, temperature=0.1
        )
        self.vision_llm = ChatOllama(
            base_url=OLLAMA_BASE_URL, model=VISION_MODEL, temperature=0.1
        )

    def describe_flow_image(self, image_path: Path, language: str = "zh") -> str:
        """
        V1 核心逻辑回归：专门处理流程图/复杂图片
        """
        with open(image_path, "rb") as img_file:
            img_b64 = base64.b64encode(img_file.read()).decode("utf-8")

        # 使用 V1 那个更好的 Prompt
        if language == "en":
            prompt = (
                "You are a technical writer. Analyze this flowchart/process diagram:\n"
                "1. Generate a **Markdown numbered list** describing each step.\n"
                "2. Use nested lists for branches or conditions.\n"
                "3. Do not hallucinate steps not visible in the image."
            )
        else:
            prompt = (
                "你是一名技术文档工程师。分析这张流程图或架构图：\n"
                "1. 请用 **Markdown 有序列表** 逐步描述图中的流程步骤；\n"
                "2. 如果有条件分支（如 Yes/No），请使用嵌套列表详细说明；\n"
                "3. 遇到泳道图，请指出不同角色负责的步骤；\n"
                "4. 只输出分析结果，不要有多余的客套话。"
            )

        message = HumanMessage(
            content=[
                {"type": "text", "text": prompt},
                {"type": "image_url", "image_url": f"data:image/jpeg;base64,{img_b64}"},
            ]
        )

        try:
            print(f"   [LLM] 正在分析图片: {image_path.name} ...")
            response = self.vision_llm.invoke([message])
            return f"\n\n> **[图片/流程图解析 - {image_path.name}]:**\n{response.content}\n\n"
        except Exception as e:
            return f"\n> [LLM 分析失败: {e}]\n"

    def describe_image(self, image_data: bytes) -> str:
        """
        兼容性方法：使用 Qwen-VL 分析图片 (流程图/复杂图表)
        """
        # 将 bytes 转为 base64 字符串
        img_b64 = base64.b64encode(image_data).decode("utf-8")

        prompt = """
        你是一个专业的文档分析助手。这是一张从文档中提取的图片，它可能是一个流程图、架构图或数据图表。
        1. 如果是流程图，请用 Mermaid 格式的代码描述它，或者是详细的文字步骤。
        2. 如果是表格截图，请将其转化为 Markdown 表格。
        3. 请不要输出多余的闲聊，直接输出分析结果。
        """

        message = HumanMessage(
            content=[
                {"type": "text", "text": prompt},
                {"type": "image_url", "image_url": f"data:image/jpeg;base64,{img_b64}"},
            ]
        )

        try:
            response = self.vision_llm.invoke([message])
            return f"\n\n> **[图片/流程图解析]:**\n{response.content}\n\n"
        except Exception as e:
            print(f"Vision LLM Error: {e}")
            return "\n> [图片解析失败]\n"

    def summarize_text(self, text: str) -> str:
        """简单文本摘要或清洗"""
        return self.text_llm.invoke(f"整理以下文本，去除乱码，保持Markdown格式:\n{text}").content