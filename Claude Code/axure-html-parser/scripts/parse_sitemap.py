# -*- coding: utf-8 -*-
"""
Axure站点地图解析脚本
从data/document.js中提取页面层级关系和名称→URL映射。

用法: python parse_sitemap.py --dir <prototype-dir> [--output <sitemap.json>]
"""

import re
import os
import json
import argparse


def parse_document_js(doc_js_path):
    """解析Axure document.js获取页面列表和层级"""
    with open(doc_js_path, 'r', encoding='utf-8-sig') as f:
        content = f.read()

    lines = content.split('\n')
    # 变量赋值通常在第5行(index 4)
    var_line = ''
    for line in lines:
        if len(line) > 1000:  # 找到最长的行（包含所有变量）
            var_line = line
            break

    if not var_line:
        return {'error': 'Cannot find variable line in document.js', 'pages': [], 'tree': []}

    # 解析字符串变量赋值: VAR="value"
    vars_map = {}
    for m in re.finditer(r'(\w+)="([^"]*)"', var_line):
        vars_map[m.group(1)] = m.group(2)

    # 提取所有页面条目: _(s,ID_VAR,u,NAME_VAR,w,x,y,URL_VAR
    page_pattern = re.compile(r'_\(s,(\w+),u,(\w+),w,x,y,(\w+)')
    all_pages = page_pattern.findall(var_line)

    pages = []
    for id_var, name_var, url_var in all_pages:
        name = vars_map.get(name_var, f'?{name_var}')
        url = vars_map.get(url_var, f'?{url_var}')
        pages.append({
            'id_var': id_var,
            'name': name,
            'url': url,
            'name_var': name_var
        })

    # 尝试解析树结构
    tree = []
    creator_match = re.search(r'var _creator = function\(\) \{ return ', var_line)
    if creator_match:
        creator_start = creator_match.end()
        try:
            tree = _parse_tree(var_line[creator_start:creator_start + 50000], vars_map)
        except Exception as e:
            tree = [{'error': str(e)}]

    return {
        'pages': pages,
        'tree': tree,
        'total_vars': len(vars_map)
    }


def _parse_tree(text, vars_map):
    """递归解析_creator返回的嵌套树结构"""
    nodes = []
    i = 0
    while i < len(text):
        m = re.search(r'_\(s,(\w+),u,(\w+),w,x,y,(\w+)', text[i:])
        if not m:
            break

        id_v = m.group(1)
        name_v = m.group(2)
        url_v = m.group(3)

        name = vars_map.get(name_v, f'?{name_v}')
        url = vars_map.get(url_v, f'?{url_v}')

        node = {'name': name, 'url': url, 'children': []}

        after_match = i + m.end()
        remaining = text[after_match:]

        if remaining.startswith(',A,['):
            # 有子节点，找到匹配的括号
            bracket_start = after_match + 3
            depth = 1
            j = bracket_start + 1
            while j < len(text) and depth > 0:
                if text[j] == '[':
                    depth += 1
                elif text[j] == ']':
                    depth -= 1
                j += 1

            children_text = text[bracket_start + 1:j - 1]
            node['children'] = _parse_tree(children_text, vars_map)
            end_pos = j + 1
        else:
            end_pos = after_match + 1

        nodes.append(node)
        i = end_pos

    return nodes


def print_tree(nodes, indent=0):
    """打印树形结构"""
    for n in nodes:
        prefix = '  ' * indent + ('├── ' if indent > 0 else '')
        print(f"{prefix}{n['name']} -> {n['url']}")
        if n.get('children'):
            print_tree(n['children'], indent + 1)


def main():
    parser = argparse.ArgumentParser(description='Parse Axure sitemap from document.js')
    parser.add_argument('--dir', required=True, help='Axure export directory path')
    parser.add_argument('--output', default=None, help='Output JSON file path')
    args = parser.parse_args()

    doc_js = os.path.join(args.dir, 'data', 'document.js')
    if not os.path.exists(doc_js):
        print(f"Error: document.js not found at {doc_js}")
        return

    result = parse_document_js(doc_js)

    if 'error' in result:
        print(f"Error: {result['error']}")
        return

    print(f"Pages: {len(result['pages'])}, Vars: {result['total_vars']}")
    print("\n=== Page List ===")
    for p in result['pages']:
        print(f"  {p['name']} -> {p['url']}")

    if result['tree']:
        print("\n=== Tree Structure ===")
        print_tree(result['tree'])

    output_path = args.output or os.path.join(args.dir, 'axure_sitemap.json')
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(f"\nOutput: {output_path}")


if __name__ == '__main__':
    main()
