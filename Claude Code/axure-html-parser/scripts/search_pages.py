# -*- coding: utf-8 -*-
"""
Axure页面关键词搜索脚本
在原型目录中按关键词搜索匹配的页面，并提取文本内容。

用法: python search_pages.py --dir <prototype-dir> --keywords "组织架构,权限,风控"
"""

import os
import re
import argparse


def extract_text_from_html(filepath):
    """从HTML文件中提取纯文本（简单方式，用于快速预览）"""
    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
        html = f.read()

    text = re.sub(r'<script[^>]*>.*?</script>', '', html, flags=re.DOTALL)
    text = re.sub(r'<style[^>]*>.*?</style>', '', text, flags=re.DOTALL)
    text = re.sub(r'<[^>]+>', '\n', text)
    lines = [l.strip() for l in text.split('\n') if l.strip()]
    return lines


def main():
    parser = argparse.ArgumentParser(description='Search Axure pages by keywords')
    parser.add_argument('--dir', required=True, help='Axure export directory path')
    parser.add_argument('--keywords', required=True, help='Comma-separated keywords')
    parser.add_argument('--preview', type=int, default=50, help='Max text lines to preview')
    args = parser.parse_args()

    keywords = [kw.strip() for kw in args.keywords.split(',') if kw.strip()]
    prototype_dir = args.dir

    # 收集所有HTML文件
    all_htmls = []
    for root, dirs, files in os.walk(prototype_dir):
        # 跳过运行时目录
        dirs[:] = [d for d in dirs if d not in {'resources', 'data', 'files', 'plugins', 'images'}]
        for f in files:
            if f.endswith('.html') and not f.startswith('_'):
                full = os.path.join(root, f)
                rel = os.path.relpath(full, prototype_dir)
                all_htmls.append((rel, full))

    print(f"Total HTML files: {len(all_htmls)}")
    print(f"Keywords: {keywords}\n")

    matched = []
    for rel, full in sorted(all_htmls):
        name = os.path.basename(rel).replace('.html', '')
        if any(kw in name for kw in keywords):
            matched.append((name, rel, full))
            print(f"  MATCH: {rel}")

    if not matched:
        print("No matching pages found.")
        return

    # 预览匹配页面的文本内容
    print(f"\n=== Matched Pages ({len(matched)}) ===")
    for name, rel, full in matched:
        lines = extract_text_from_html(full)
        print(f"\n--- {name} ({len(lines)} text lines) ---")
        for line in lines[:args.preview]:
            print(f"  {line}")
        if len(lines) > args.preview:
            print(f"  ... ({len(lines) - args.preview} more lines)")


if __name__ == '__main__':
    main()
