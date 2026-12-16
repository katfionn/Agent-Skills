# -*- coding: utf-8 -*-
"""
Axure HTML原型文本提取脚本
从Axure导出的HTML文件中提取业务文本，过滤框架噪声。

用法: python extract_axure.py --dir <prototype-dir> [--output <output.json>]
"""

import os
import re
import json
import argparse
from html.parser import HTMLParser

# Axure入口/框架页面（跳过）
SKIP_FILES = {
    'index.html', 'start.html', 'start_with_pages.html',
    'start_c_1.html', '_blank.html'
}

# Axure运行时目录（跳过）
SKIP_DIRS = {'resources', 'files', 'data', 'plugins', 'images', 'css', 'js'}


class AxureContentExtractor(HTMLParser):
    """从Axure导出的HTML中提取业务文本内容"""

    def __init__(self):
        super().__init__()
        self.in_base = False
        self.in_text_div = False
        self.in_span = False
        self.depth = 0
        self.base_depth = 0
        self.texts = []
        self.current_element_info = {}
        self.element_stack = []

    def handle_starttag(self, tag, attrs):
        attrs_dict = dict(attrs)
        element_id = attrs_dict.get('id', '')
        css_class = attrs_dict.get('class', '')

        if element_id == 'base':
            self.in_base = True
            self.base_depth = self.depth

        if self.in_base:
            # Axure中文本在 _text 后缀的div中
            if tag == 'div' and element_id.endswith('_text'):
                self.in_text_div = True
                parent_class = ''
                for i in range(len(self.element_stack) - 1, -1, -1):
                    if self.element_stack[i].get('tag') == 'div':
                        parent_class = self.element_stack[i].get('class', '')
                        break
                self.current_element_info = {
                    'id': element_id,
                    'parent_class': parent_class,
                    'text_parts': []
                }

            if self.in_text_div and tag == 'span':
                self.in_span = True

            if tag == 'div':
                self.element_stack.append({
                    'tag': tag, 'id': element_id, 'class': css_class
                })

        self.depth += 1

    def handle_endtag(self, tag):
        self.depth -= 1

        if tag == 'span' and self.in_span:
            self.in_span = False

        if tag == 'div' and self.in_text_div:
            self.in_text_div = False
            if self.current_element_info.get('text_parts'):
                full_text = ''.join(self.current_element_info['text_parts']).strip()
                if full_text and not self._is_axure_noise(full_text):
                    self.texts.append({
                        'text': full_text,
                        'element_id': self.current_element_info['id'],
                        'parent_class': self.current_element_info['parent_class']
                    })
            self.current_element_info = {}

        if tag == 'div' and self.element_stack:
            self.element_stack.pop()

        if tag == 'div' and self.in_base and self.depth <= self.base_depth:
            self.in_base = False

    def handle_data(self, data):
        if self.in_span and self.in_text_div:
            stripped = data.strip()
            if stripped:
                self.current_element_info.setdefault('text_parts', []).append(stripped)

    @staticmethod
    def _is_axure_noise(text):
        """过滤Axure框架自带的无意义文本"""
        noise_patterns = [
            r'^\s*$',
            r'^Untitled',
            r'^Page \d+',
            r'^Local Preview',
            r'^Share Prototype',
            r'^Collapse$',
            r'^CLOSE$',
        ]
        for pattern in noise_patterns:
            if re.match(pattern, text, re.IGNORECASE):
                return True
        return False


def extract_from_html(filepath):
    """从单个HTML文件中提取业务文本"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception as e:
        return {'error': str(e), 'texts': []}

    extractor = AxureContentExtractor()
    try:
        extractor.feed(content)
    except Exception as e:
        return {'error': str(e), 'texts': extractor.texts}

    return {'texts': extractor.texts}


def main():
    parser = argparse.ArgumentParser(description='Extract text from Axure HTML prototype')
    parser.add_argument('--dir', required=True, help='Axure export directory path')
    parser.add_argument('--output', default=None, help='Output JSON file path')
    args = parser.parse_args()

    prototype_dir = args.dir
    if not os.path.isdir(prototype_dir):
        print(f"Error: directory not found: {prototype_dir}")
        return

    # 只处理根目录下的HTML文件
    html_files = []
    for item in sorted(os.listdir(prototype_dir)):
        if item.endswith('.html') and os.path.isfile(os.path.join(prototype_dir, item)):
            if item.lower() not in SKIP_FILES:
                html_files.append(item)

    results = {}
    for filename in html_files:
        filepath = os.path.join(prototype_dir, filename)
        page_name = filename.replace('.html', '')
        extraction = extract_from_html(filepath)

        # 去重并保持顺序
        seen = set()
        unique_texts = []
        for item in extraction.get('texts', []):
            text = item['text']
            if text not in seen:
                seen.add(text)
                unique_texts.append(item)

        results[page_name] = {
            'text_count': len(unique_texts),
            'texts': unique_texts,
            'error': extraction.get('error')
        }
        print(f"[OK] {page_name}: {len(unique_texts)} texts")

    # 输出JSON
    output_path = args.output or os.path.join(prototype_dir, 'axure_extracted.json')
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    total = sum(r['text_count'] for r in results.values())
    print(f"\nPages: {len(results)}, Total texts: {total}")
    print(f"Output: {output_path}")


if __name__ == '__main__':
    main()
