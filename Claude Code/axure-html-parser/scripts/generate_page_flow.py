# -*- coding: utf-8 -*-
"""
Axure 页面流程图生成脚本（Mermaid 格式）
从 data/document.js 页面层级 + data.js interactionMap 提取页面跳转关系，
生成 Mermaid flowchart，供无视觉能力的文本 AI 理解原型的交互逻辑。

用法:
  python generate_page_flow.py --dir <prototype-dir> [--output <flow.md>]
  python generate_page_flow.py --dir <prototype-dir> --interactions  # 含交互事件详情

输出:
  - Mermaid flowchart（页面跳转关系）
  - 页面层级树（文字版）
  - 各页面交互事件摘要

视觉能力路由：
  本脚本对应 AXURE_OUTPUT_MODE=text 或无任何视觉能力的场景。
"""

import os
import re
import json
import argparse


# ─── 站点地图解析（复用 parse_sitemap.py 逻辑）────────────────

def parse_sitemap(prototype_dir):
    """解析 data/document.js，返回页面列表和树结构"""
    doc_js = os.path.join(prototype_dir, 'data', 'document.js')
    if not os.path.isfile(doc_js):
        return [], []

    with open(doc_js, encoding='utf-8-sig', errors='replace') as f:
        content = f.read()

    # 找最长行（包含所有变量）
    var_line = max(content.split('\n'), key=len, default='')

    # 提取字符串变量
    vm = {}
    for m in re.finditer(r'(\w+)="([^"]*)"', var_line):
        vm[m.group(1)] = m.group(2)

    # 提取页面条目
    pages = []
    for m in re.finditer(r'_\(s,(\w+),u,(\w+),w,x,y,(\w+)', var_line):
        name = vm.get(m.group(2), '?')
        url = vm.get(m.group(3), '?')
        pages.append({'name': name, 'url': url})

    # 解析树结构
    tree = _parse_tree(var_line, vm)
    return pages, tree


def _parse_tree(text, vm):
    nodes = []
    i = 0
    while i < len(text):
        m = re.search(r'_\(s,(\w+),u,(\w+),w,x,y,(\w+)', text[i:])
        if not m:
            break
        name = vm.get(m.group(2), '?')
        url = vm.get(m.group(3), '?')
        node = {'name': name, 'url': url, 'children': []}
        after = i + m.end()
        if text[after:after + 4] == ',A,[':
            bracket_start = after + 3
            depth = 1; j = bracket_start + 1
            while j < len(text) and depth > 0:
                if text[j] == '[': depth += 1
                elif text[j] == ']': depth -= 1
                j += 1
            node['children'] = _parse_tree(text[bracket_start + 1:j - 1], vm)
            end_pos = j + 1
        else:
            end_pos = after + 1
        nodes.append(node)
        i = end_pos
    return nodes


# ─── data.js 交互事件提取（轻量版）──────────────────────────

def _qs(text, pos):
    q = text[pos]; pos += 1; parts = []
    n = len(text)
    while pos < n:
        c = text[pos]
        if c == '\\':
            pos += 1
            if pos >= n: break
            parts.append(text[pos]); pos += 1
        elif c == q:
            pos += 1; break
        else:
            parts.append(c); pos += 1
    return ''.join(parts), pos


def extract_page_interactions(data_js_path):
    """
    从单个 data.js 提取交互事件摘要。
    返回 [(event_type, action_type, description), ...] 列表。
    """
    try:
        with open(data_js_path, encoding='utf-8', errors='replace') as f:
            content = f.read()
    except Exception:
        return []

    # 提取字符串变量映射
    vm = {}
    for m in re.finditer(r'\b([a-zA-Z_$]\w*)\s*=\s*"', content):
        pos = m.end() - 1
        try:
            val, _ = _qs(content, pos)
            vm[m.group(1)] = val
        except Exception:
            pass

    # 找 interactionMap 变量名
    im_var = next((k for k, v in vm.items() if v == 'interactionMap'), None)
    if not im_var:
        return []

    # 找事件类型变量（如 onClick, onMouseHover 等）
    event_vars = {k: v for k, v in vm.items()
                  if isinstance(v, str) and v.startswith('on') and len(v) < 30}
    # 找动作类型变量（如 linkWindow, fadeWidget 等）
    action_vars = {k: v for k, v in vm.items()
                   if isinstance(v, str) and v in (
                       'linkWindow', 'fadeWidget', 'setPanelState',
                       'show', 'hide', 'move', 'wait', 'other')}

    # 搜索所有 interactionMap 出现的位置
    interactions = []
    for m in re.finditer(re.escape(im_var) + r',_\(', content):
        # 找到这个 _(后面的内容，提取事件类型
        snippet = content[m.end() - 2:m.end() + 500]
        # 找事件变量名
        inner_m = re.match(r'_\((\w+),', snippet)
        if inner_m:
            ev_var = inner_m.group(1)
            ev_name = vm.get(ev_var, ev_var)
            # 在 snippet 里找 action 类型
            for av, an in action_vars.items():
                if av in snippet:
                    interactions.append({
                        'event': ev_name,
                        'action': an,
                    })
                    break
            else:
                interactions.append({'event': ev_name, 'action': 'unknown'})

    return interactions


# ─── Mermaid 生成 ────────────────────────────────────────────

def _safe_id(name):
    """将页面名转为 Mermaid 安全节点 ID"""
    return re.sub(r'[^\w\u4e00-\u9fff]', '_', name)


def _escape_label(name):
    """Mermaid 节点标签转义"""
    return name.replace('"', "'").replace('[', '(').replace(']', ')')


def build_mermaid_flow(pages, tree, interactions_by_page):
    """
    生成 Mermaid flowchart。

    策略：
    1. 从站点地图树建立父子层级关系
    2. 从 interactionMap 建立 linkWindow 跳转关系
    3. 隐含关系：同一父节点的子页面组成一个逻辑分组
    """
    lines = ['```mermaid', 'flowchart TD']

    # 定义所有页面节点
    lines.append('')
    lines.append('  %% 页面节点')
    for p in pages:
        pid = _safe_id(p['name'])
        label = _escape_label(p['name'])
        lines.append(f'  {pid}["{label}"]')

    # 层级关系（父→子）
    lines.append('')
    lines.append('  %% 页面层级（导航结构）')

    def _add_tree_edges(nodes, parent_name=None):
        for node in nodes:
            nid = _safe_id(node['name'])
            if parent_name:
                pid = _safe_id(parent_name)
                lines.append(f'  {pid} --> {nid}')
            if node.get('children'):
                _add_tree_edges(node['children'], node['name'])

    _add_tree_edges(tree)

    # 交互跳转关系
    has_links = False
    for page_name, inter_list in interactions_by_page.items():
        link_actions = [i for i in inter_list if i.get('action') == 'linkWindow']
        if link_actions:
            if not has_links:
                lines.append('')
                lines.append('  %% 交互跳转（onClick → linkWindow）')
                has_links = True
            pid = _safe_id(page_name)
            for act in link_actions:
                lines.append(f'  {pid} -->|"{act["event"]}"| ???')

    # 交互事件摘要（注释形式）
    lines.append('')
    lines.append('  %% 交互事件摘要')
    for page_name, inter_list in interactions_by_page.items():
        if inter_list:
            events = ', '.join(set(i['event'] for i in inter_list))
            actions = ', '.join(set(i['action'] for i in inter_list))
            pid = _safe_id(page_name)
            lines.append(f'  %% {page_name}: events=[{events}] actions=[{actions}]')

    lines.append('```')
    return '\n'.join(lines)


def build_tree_text(tree, indent=0):
    """生成文字版页面层级树"""
    lines = []
    for node in tree:
        prefix = '  ' * indent + ('├── ' if indent > 0 else '')
        has_events = ''
        lines.append(f'{prefix}{node["name"]}')
        if node.get('children'):
            lines.extend(build_tree_text(node['children'], indent + 1).split('\n'))
    return '\n'.join(filter(None, lines))


# ─── 主入口 ──────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description='Generate Mermaid page flow from Axure prototype'
    )
    parser.add_argument('--dir', required=True, help='Axure export directory')
    parser.add_argument('--output', default=None, help='Output Markdown file path')
    parser.add_argument('--interactions', action='store_true',
                        help='Include per-page interaction event analysis')
    args = parser.parse_args()

    if not os.path.isdir(args.dir):
        print(f'Error: {args.dir} not found')
        return

    # 1. 解析站点地图
    pages, tree = parse_sitemap(args.dir)
    print(f'Pages: {len(pages)}')

    # 2. 提取各页面交互事件（可选）
    interactions_by_page = {}
    if args.interactions:
        files_dir = os.path.join(args.dir, 'files')
        if os.path.isdir(files_dir):
            for page_name in sorted(os.listdir(files_dir)):
                data_js = os.path.join(files_dir, page_name, 'data.js')
                if os.path.isfile(data_js):
                    inter = extract_page_interactions(data_js)
                    if inter:
                        interactions_by_page[page_name] = inter
                        print(f'  {page_name}: {len(inter)} interaction(s)')

    # 3. 生成 Mermaid 流程图
    mermaid = build_mermaid_flow(pages, tree, interactions_by_page)

    # 4. 生成页面层级文字树
    tree_text = build_tree_text(tree)

    # 5. 生成交互事件摘要表格
    interaction_table = ''
    if interactions_by_page:
        rows = ['| 页面 | 事件类型 | 动作类型 |', '|------|---------|---------|']
        for page_name, inters in sorted(interactions_by_page.items()):
            events = ', '.join(sorted(set(i['event'] for i in inters)))
            actions = ', '.join(sorted(set(i['action'] for i in inters)))
            rows.append(f'| {page_name} | {events} | {actions} |')
        interaction_table = '\n'.join(rows)

    # 6. 组合 Markdown 输出
    output_parts = [
        f'# Axure 原型流程文档',
        f'',
        f'> 生成自：`{args.dir}`  ',
        f'> 页面总数：{len(pages)}',
        f'',
        f'## 页面层级结构',
        f'',
        f'```',
        tree_text,
        f'```',
        f'',
        f'## 页面跳转流程图',
        f'',
        mermaid,
    ]

    if interaction_table:
        output_parts += [
            f'',
            f'## 交互事件摘要',
            f'',
            interaction_table,
        ]

    if pages:
        output_parts += [
            f'',
            f'## 全部页面列表',
            f'',
        ]
        for p in pages:
            output_parts.append(f'- **{p["name"]}** → `{p["url"]}`')

    output_md = '\n'.join(output_parts)

    # 输出
    output_path = args.output or os.path.join(args.dir, 'axure_page_flow.md')
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(output_md)
    print(f'\nOutput: {output_path}')

    # 在终端打印 Mermaid 代码块
    print()
    print(mermaid)


if __name__ == '__main__':
    main()
