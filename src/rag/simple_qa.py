"""
简单的 RAG 评测脚本
用于评估不同解析器生成的文档质量
"""

import os
import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.config import OUTPUT_DIR
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage

def evaluate_all_versions(test_questions=None):
    """
    评估所有解析器版本的结果
    """
    if test_questions is None:
        test_questions = [
            "这个文档的主要目的是什么？",
            "文档中提到了哪些关键步骤？",
            "有什么重要的数据或图表吗？",
            "总结文档的核心内容。"
        ]

    # 初始化 LLM
    llm = ChatOllama(
        base_url="http://localhost:11434",
        model="qwen2.5:8b",
        temperature=0.1
    )

    # 查找所有结果文件
    result_files = list(OUTPUT_DIR.glob("result_*.md"))

    if not result_files:
        print("❌ 未找到解析结果文件。请先运行解析器。")
        return

    print("🧪 开始 RAG 评测...")
    print("=" * 50)

    for result_file in result_files:
        parser_name = result_file.stem.replace("result_", "")
        print(f"\n📊 评测解析器: {parser_name}")
        print("-" * 30)

        # 读取解析结果
        try:
            with open(result_file, 'r', encoding='utf-8') as f:
                content = f.read()
        except Exception as e:
            print(f"❌ 读取文件失败: {e}")
            continue

        # 评测每个问题
        for i, question in enumerate(test_questions, 1):
            print(f"\n❓ 问题 {i}: {question}")

            prompt = f"""
            基于以下文档内容，请回答用户的问题。请给出简洁、准确的答案。

            文档内容：
            {content[:2000]}  # 限制长度避免 token 超限

            用户问题：{question}

            请回答：
            """

            try:
                message = HumanMessage(content=prompt)
                response = llm.invoke([message])
                print(f"💬 回答: {response.content}")
            except Exception as e:
                print(f"❌ LLM 调用失败: {e}")

if __name__ == "__main__":
    # 自定义测试问题
    custom_questions = [
        "请总结这个文档的主要内容。",
        "文档中包含了哪些技术要点？",
        "有什么重要的流程或步骤需要了解？"
    ]

    evaluate_all_versions(custom_questions)