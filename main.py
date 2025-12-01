import argparse
import time
from pathlib import Path
from src.config import DATA_DIR, OUTPUT_DIR
from src.parsers import (
    parser_markitdown,
    parser_docling,
    parser_surya_pdftable,
    parser_omniparse
)
from src.utils import clean_temp_directory

def run_parser(method_name, parser_module, docx_path):
    """通用运行器"""
    print(f"\n{'='*10} 正在运行: {method_name} {'='*10}")
    start_time = time.time()

    # 每个解析器分配一个独立的临时目录
    temp_dir = OUTPUT_DIR / f"temp_{method_name}"

    try:
        # 统一接口调用
        markdown_content = parser_module.parse(docx_path, temp_dir)

        # 保存结果
        output_file = OUTPUT_DIR / f"result_{method_name}.md"
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(markdown_content)

        print(f"✅ 完成! 耗时: {time.time() - start_time:.2f}s")
        print(f"📄 结果: {output_file}")

        # 清理临时目录
        clean_temp_directory(temp_dir)

    except Exception as e:
        print(f"❌ 运行失败: {e}")
        import traceback
        traceback.print_exc()

def main():
    parser = argparse.ArgumentParser(description="V3 文档解析器 (集成多种策略)")
    parser.add_argument('--file', type=str, default='test.docx', help="输入文件")
    parser.add_argument('--method', type=str, required=True,
                        choices=['markitdown', 'docling', 'surya_pdftable', 'omniparse', 'all'],
                        help="选择解析策略，或使用 'all' 运行全部")

    args = parser.parse_args()
    file_path = DATA_DIR / args.file

    if not file_path.exists():
        print(f"❌ 文件未找到: {file_path}")
        return

    # 注册可用的解析器
    strategies = {
        'markitdown': parser_markitdown,
        'docling': parser_docling,
        'surya_pdftable': parser_surya_pdftable,
        'omniparse': parser_omniparse
    }

    if args.method == 'all':
        print("🚀 启动全量对比模式...")
        for name, module in strategies.items():
            run_parser(name, module, file_path)
    else:
        run_parser(args.method, strategies[args.method], file_path)

if __name__ == "__main__":
    main()