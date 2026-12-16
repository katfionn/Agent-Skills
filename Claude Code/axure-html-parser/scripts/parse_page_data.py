# -*- coding: utf-8 -*-
"""
Axure data.js 解析脚本
从 files/<pageName>/data.js 中提取对象树，识别：
  - 隐藏元素 (visible=false)
  - 连线 (type=connector)，含粉红色连线 (#EC808D)
  - 交互事件 (interactionMap)

用法:
  # 解析单页
  python parse_page_data.py --dir <prototype-dir> --page <pageName>
  # 解析全部页面
  python parse_page_data.py --dir <prototype-dir> --all [--output <output.json>]

依赖: 仅 Python 标准库 (re, os, json, argparse)
"""

import re
import os
import json
import argparse


# ─── 第一步：变量映射提取 ───────────────────────────────────────

def extract_var_map(content):
    """
    扫描 data.js 内容，提取所有 var NAME=VALUE 声明，
    构建 {变量名: 实际值} 映射表。

    关键约束（已通过47个页面验证）：
    - 变量名每次导出都不同，必须通过值匹配定位语义
    - 值类型：字符串、整数、十六进制、浮点、bool、null、new Date()
    """
    var_map = {}
    pos = 0
    length = len(content)

    while pos < length:
        m = re.search(r'\bvar\s+', content[pos:])
        if not m:
            break

        block_start = pos + m.end()
        advance = pos + m.start() + 1
        pos = advance  # 推进，避免死循环

        # 跳过函数定义 (var _ = function 或 var _creator = function)
        peek = content[block_start:block_start + 40]
        if re.match(r'[a-zA-Z_$][a-zA-Z0-9_$]*\s*=\s*function', peek):
            continue

        # 找到声明块的结束分号
        end = _find_stmt_end(content, block_start)
        block = content[block_start:end]

        # 仅解析扁平赋值（跳过包含嵌套函数调用的块）
        if 'function' not in block:
            _parse_var_assignments(block, var_map)

    return var_map


def _find_stmt_end(content, start):
    """找到语句结束分号，跳过字符串/括号内的分号"""
    pos = start
    length = len(content)
    depth = 0

    while pos < length:
        c = content[pos]
        if c in ('"', "'"):
            _, pos = _read_string(content, pos)
        elif c in ('(', '['):
            depth += 1
            pos += 1
        elif c in (')', ']'):
            depth -= 1
            pos += 1
        elif c == ';' and depth == 0:
            return pos
        else:
            pos += 1
    return pos


def _parse_var_assignments(block, var_map):
    """解析 NAME=VALUE, NAME=VALUE, ... 形式的赋值列表"""
    pos = 0
    length = len(block)

    while pos < length:
        # 跳过空白
        while pos < length and block[pos] in ' \t\n\r':
            pos += 1
        if pos >= length:
            break

        # 读取变量名
        name_m = re.match(r'([a-zA-Z_$][a-zA-Z0-9_$]*)', block[pos:])
        if not name_m:
            # 找下一个逗号继续
            nc = block.find(',', pos)
            pos = nc + 1 if nc != -1 else length
            continue

        var_name = name_m.group(1)
        pos += len(var_name)

        # 跳过空白，期待 '='
        while pos < length and block[pos] in ' \t\n\r':
            pos += 1
        if pos >= length or block[pos] != '=':
            nc = block.find(',', pos)
            pos = nc + 1 if nc != -1 else length
            continue
        pos += 1  # 跳过 '='

        # 跳过空白
        while pos < length and block[pos] in ' \t\n\r':
            pos += 1

        # 读取标量值
        value, pos = _read_scalar(block, pos)
        var_map[var_name] = value

        # 跳过逗号
        while pos < length and block[pos] in ' \t\n\r':
            pos += 1
        if pos < length and block[pos] == ',':
            pos += 1


def _read_scalar(text, pos):
    """读取一个标量值，返回 (value, new_pos)"""
    length = len(text)
    if pos >= length:
        return None, pos

    c = text[pos]

    if c in ('"', "'"):
        return _read_string(text, pos)

    if text[pos:pos + 4] == 'new ':
        paren = text.find('(', pos)
        if paren != -1:
            depth = 0
            end = paren
            while end < length:
                if text[end] == '(':
                    depth += 1
                elif text[end] == ')':
                    depth -= 1
                    if depth == 0:
                        return text[pos:end + 1], end + 1
                end += 1
        return None, pos

    hex_m = re.match(r'0[xX][0-9a-fA-F]+', text[pos:])
    if hex_m:
        return int(hex_m.group(0), 16), pos + len(hex_m.group(0))

    num_m = re.match(r'-?[0-9]+(?:\.[0-9]+)?', text[pos:])
    if num_m:
        s = num_m.group(0)
        return (float(s) if '.' in s else int(s)), pos + len(s)

    for kw, val in [('true', True), ('false', False), ('null', None), ('undefined', None)]:
        if text[pos:pos + len(kw)] == kw:
            nxt = pos + len(kw)
            if nxt >= length or not (text[nxt].isalnum() or text[nxt] == '_'):
                return val, nxt

    return None, pos + 1


def _read_string(text, pos):
    """读取带转义的字符串字面量，返回 (str, new_pos)"""
    quote = text[pos]
    pos += 1
    parts = []
    length = len(text)

    while pos < length:
        c = text[pos]
        if c == '\\':
            pos += 1
            if pos >= length:
                break
            esc = text[pos]
            if esc == 'u' and pos + 4 < length:
                try:
                    parts.append(chr(int(text[pos + 1:pos + 5], 16)))
                    pos += 5
                    continue
                except ValueError:
                    pass
            parts.append({'n': '\n', 't': '\t', 'r': '\r'}.get(esc, esc))
            pos += 1
        elif c == quote:
            pos += 1
            break
        else:
            parts.append(c)
            pos += 1

    return ''.join(parts), pos


# ─── 第二步：逆向映射（值 → 变量名） ──────────────────────────

def build_reverse_map(var_map):
    """
    构建 实际值 → 变量名 的逆向映射。
    用于定位"哪个变量名代表'visible'、'connector'等语义"。
    """
    rev = {}
    for k, v in var_map.items():
        # 字符串和整数值可以安全反查
        if isinstance(v, (str, int, bool, float)):
            key = repr(v) if isinstance(v, bool) else v
            rev.setdefault(key, []).append(k)
    return rev


def find_vars_for_value(var_map, target):
    """找到 var_map 中所有值等于 target 的变量名列表"""
    return [k for k, v in var_map.items() if v == target]


# ─── 第三步：Widget 列表提取 ──────────────────────────────────

def find_objects_array(content, var_map):
    """
    在 _creator 返回的对象树中定位 "objects" 数组的文本范围。
    返回数组内容字符串（中括号内部），或 None。
    """
    objects_vars = find_vars_for_value(var_map, "objects")
    if not objects_vars:
        return None

    # 找到 _creator 函数体开始位置
    creator_m = re.search(r'var _creator\s*=\s*function', content)
    search_from = creator_m.end() if creator_m else 0

    # 在 _creator 体内搜索 <objects_var>,[ 模式
    for obj_var in objects_vars:
        pattern = re.escape(obj_var) + r'\s*,\s*\['
        m = re.search(pattern, content[search_from:])
        if m:
            bracket_start = search_from + m.end() - 1  # position of '['
            # 找到匹配的 ']'
            end = _find_bracket_end(content, bracket_start)
            return content[bracket_start + 1:end]

    return None


def _find_bracket_end(content, start):
    """找到 content[start]='[' 对应的闭括号位置"""
    depth = 0
    pos = start
    length = len(content)

    while pos < length:
        c = content[pos]
        if c in ('"', "'"):
            _, pos = _read_string(content, pos)
        elif c == '[' or c == '(':
            depth += 1
            pos += 1
        elif c == ']':
            depth -= 1
            if depth == 0:
                return pos
            pos += 1
        elif c == ')':
            depth -= 1
            pos += 1
        else:
            pos += 1

    return pos


def split_top_level_widgets(array_content):
    """
    将 objects 数组内容按顶层逗号分割，每段是一个 widget 的 _(...) 调用文本。
    顶层 = 不在括号/引号内。
    """
    widgets = []
    current_start = 0
    depth = 0
    pos = 0
    length = len(array_content)

    while pos < length:
        c = array_content[pos]
        if c in ('"', "'"):
            _, pos = _read_string(array_content, pos)
        elif c in ('(', '['):
            depth += 1
            pos += 1
        elif c in (')', ']'):
            depth -= 1
            pos += 1
        elif c == ',' and depth == 0:
            segment = array_content[current_start:pos].strip()
            if segment:
                widgets.append(segment)
            current_start = pos + 1
            pos += 1
        else:
            pos += 1

    # 最后一段
    last = array_content[current_start:].strip()
    if last:
        widgets.append(last)

    return widgets


# ─── 第四步：Widget 属性提取 ──────────────────────────────────

def parse_widget(widget_text, var_map, semantic_vars):
    """
    从单个 widget 文本（一个 _() 调用）中提取关键属性。

    semantic_vars: {语义名: [变量名列表]} 如 {"visible": ["bE"], "false": ["bh"], ...}
    返回 dict，已将变量名解析为语义值。
    """
    if not widget_text.startswith('_('):
        return None

    # 提取 _() 内部的参数列表文本
    inner_start = 2  # 跳过 '_('
    inner_end = _find_paren_end(widget_text, 1)  # 找到匹配 ')'
    inner = widget_text[inner_start:inner_end]

    # 按顶层逗号分割为 token 列表
    tokens = _split_tokens(inner)

    result = {}
    # 成对处理 (key_token, value_token)
    for i in range(0, len(tokens) - 1, 2):
        key_tok = tokens[i].strip()
        val_tok = tokens[i + 1].strip() if i + 1 < len(tokens) else ''

        # 解析 key → 语义属性名
        key_val = var_map.get(key_tok, key_tok)
        if not isinstance(key_val, str):
            continue

        # 解析 value
        resolved_val = _resolve_value(val_tok, var_map)
        result[key_val] = resolved_val

    return result


def _find_paren_end(text, start_depth):
    """从 text[0]='_(' 开始，找到对应 ')' 的位置（不含）"""
    depth = start_depth
    pos = 2  # 已跳过 '_('
    length = len(text)

    while pos < length:
        c = text[pos]
        if c in ('"', "'"):
            _, pos = _read_string(text, pos)
        elif c in ('(', '['):
            depth += 1
            pos += 1
        elif c == ')':
            depth -= 1
            if depth == 0:
                return pos
            pos += 1
        elif c == ']':
            depth -= 1
            pos += 1
        else:
            pos += 1

    return length


def _split_tokens(text):
    """按顶层逗号分割 token，保留嵌套结构"""
    tokens = []
    current_start = 0
    depth = 0
    pos = 0
    length = len(text)

    while pos < length:
        c = text[pos]
        if c in ('"', "'"):
            _, pos = _read_string(text, pos)
        elif c in ('(', '['):
            depth += 1
            pos += 1
        elif c in (')', ']'):
            depth -= 1
            pos += 1
        elif c == ',' and depth == 0:
            tokens.append(text[current_start:pos].strip())
            current_start = pos + 1
            pos += 1
        else:
            pos += 1

    last = text[current_start:].strip()
    if last:
        tokens.append(last)

    return tokens


def _resolve_value(token, var_map):
    """将 token 解析为 Python 值"""
    token = token.strip()
    if not token:
        return None

    # 字符串字面量
    if token and token[0] in ('"', "'"):
        val, _ = _read_string(token, 0)
        return val

    # 嵌套 _() 对象 → 递归解析为 dict
    if token.startswith('_('):
        return _parse_inline_obj(token, var_map)

    # 数组
    if token.startswith('['):
        return _parse_inline_array(token, var_map)

    # 十六进制
    if re.match(r'^0[xX][0-9a-fA-F]+$', token):
        return int(token, 16)

    # 数字
    if re.match(r'^-?[0-9]+(?:\.[0-9]+)?$', token):
        return float(token) if '.' in token else int(token)

    # 关键字
    if token == 'true': return True
    if token == 'false': return False
    if token in ('null', 'undefined'): return None

    # 变量引用
    if re.match(r'^[a-zA-Z_$][a-zA-Z0-9_$]*$', token):
        if token in var_map:
            return var_map[token]
        return f'__var:{token}__'

    return token


def _parse_inline_obj(text, var_map):
    """解析 _(...) 调用为 dict，处理嵌套"""
    if not text.startswith('_('):
        return {}

    inner_end = _find_paren_end(text, 1)
    inner = text[2:inner_end]
    tokens = _split_tokens(inner)
    result = {}

    for i in range(0, len(tokens) - 1, 2):
        key_tok = tokens[i].strip()
        val_tok = tokens[i + 1].strip() if i + 1 < len(tokens) else ''
        key_val = var_map.get(key_tok, key_tok)
        if not isinstance(key_val, str):
            continue
        result[key_val] = _resolve_value(val_tok, var_map)

    return result


def _parse_inline_array(text, var_map):
    """解析 [...] 为 list"""
    if not text.startswith('['):
        return []

    # 找到匹配的 ]
    end = _find_bracket_end(text, 0)
    inner = text[1:end]
    tokens = _split_tokens(inner)
    return [_resolve_value(t, var_map) for t in tokens if t.strip()]


# ─── 第五步：分类与输出 ──────────────────────────────────────

PINK_COLOR = 0xFFEC808D


def classify_widgets(widgets_parsed):
    """
    将已解析的 widget dict 列表分类为：
    - hidden_elements: visible=false 的元素
    - connectors: type="connector" 的元素
    - interactions: 有 interactionMap 的元素
    """
    hidden_elements = []
    connectors = []
    interactions = []

    for idx, w in enumerate(widgets_parsed):
        if not isinstance(w, dict):
            continue

        # 隐藏元素
        if w.get('visible') is False:
            hidden_elements.append(_widget_summary(w, idx))

        # 连线（type="connector" 或 friendlyType="连接"）
        is_connector = (w.get('type') == 'connector' or w.get('friendlyType') == '连接')
        if is_connector:
            summary = _widget_summary(w, idx)
            # 检查粉红色
            raw_color = _extract_border_color_raw(w)
            summary['is_pink'] = (raw_color == PINK_COLOR)
            if raw_color is not None:
                summary['border_color'] = '#{:06X}'.format(raw_color & 0xFFFFFF)
                summary['border_color_raw'] = '0x{:08X}'.format(raw_color)
            connectors.append(summary)

        # 交互事件
        interaction_map = w.get('interactionMap')
        if isinstance(interaction_map, dict) and interaction_map:
            interactions.append({
                'widget_id': w.get('id'),
                'label': w.get('label', ''),
                'x': w.get('x'),
                'y': w.get('y'),
                'width': w.get('width'),
                'height': w.get('height'),
                'type': w.get('type'),
                'friendlyType': w.get('friendlyType'),
                'array_index': idx,
                'events': _simplify_interaction_map(interaction_map),
            })

    return hidden_elements, connectors, interactions


def _widget_summary(w, idx):
    """提取 widget 的摘要信息"""
    summary = {'array_index': idx}
    for field in ['id', 'label', 'type', 'friendlyType', 'visible',
                  'opacity', 'x', 'y', 'width', 'height']:
        v = w.get(field)
        if v is not None:
            summary[field] = v
    return summary


def _extract_border_color_raw(w):
    """从 widget 的 style.borderFill.color 提取原始整数颜色值"""
    style = w.get('style')
    if not isinstance(style, dict):
        return None
    bf = style.get('borderFill')
    if not isinstance(bf, dict):
        return None
    color = bf.get('color')
    return color if isinstance(color, int) else None


def _simplify_interaction_map(interaction_map):
    """将 interactionMap dict 简化为可读结构"""
    result = {}
    for event_type, event_data in interaction_map.items():
        if not isinstance(event_data, dict):
            continue
        cases_raw = event_data.get('cases', [])
        if not isinstance(cases_raw, list):
            continue
        cases_out = []
        for case in cases_raw:
            if not isinstance(case, dict):
                continue
            actions_raw = case.get('actions', [])
            actions_out = []
            for act in (actions_raw if isinstance(actions_raw, list) else []):
                if isinstance(act, dict):
                    a = {k: v for k, v in act.items()
                         if k in ('action', 'description', 'target', 'widgetId', 'stateName')}
                    if a:
                        actions_out.append(a)
            case_out = {'actions': actions_out}
            for k in ('caseColorHex', 'description', 'condition'):
                if case.get(k):
                    case_out[k] = case[k]
            cases_out.append(case_out)
        result[event_type] = cases_out
    return result


# ─── 主分析入口 ──────────────────────────────────────────────

def analyze_page(data_js_path):
    """
    分析单个 data.js 文件，返回结构化分析结果。
    """
    try:
        with open(data_js_path, 'r', encoding='utf-8', errors='replace') as f:
            content = f.read()
    except Exception as e:
        return {'error': str(e), 'path': data_js_path}

    # 1. 提取变量映射表
    var_map = extract_var_map(content)

    # 2. 定位 objects 数组
    array_content = find_objects_array(content, var_map)
    if array_content is None:
        return {
            'path': data_js_path,
            'error': 'objects array not found',
            'var_count': len(var_map),
        }

    # 3. 分割 widget 文本段
    widget_texts = split_top_level_widgets(array_content)

    # 4. 解析每个 widget
    widgets_parsed = []
    for wt in widget_texts:
        w = parse_widget(wt, var_map, semantic_vars={})
        if w:
            widgets_parsed.append(w)

    # 5. 分类
    hidden_elements, connectors, interactions = classify_widgets(widgets_parsed)

    return {
        'path': data_js_path,
        'var_count': len(var_map),
        'widget_count': len(widgets_parsed),
        'hidden_elements': hidden_elements,
        'hidden_count': len(hidden_elements),
        'connectors': connectors,
        'connector_count': len(connectors),
        'pink_connector_count': sum(1 for c in connectors if c.get('is_pink')),
        'interactions': interactions,
        'interaction_count': len(interactions),
    }


def find_data_js_files(prototype_dir):
    """枚举 files/<pageName>/data.js 文件列表"""
    files_dir = os.path.join(prototype_dir, 'files')
    if not os.path.isdir(files_dir):
        return []

    result = []
    for page_name in sorted(os.listdir(files_dir)):
        page_dir = os.path.join(files_dir, page_name)
        data_js = os.path.join(page_dir, 'data.js')
        if os.path.isfile(data_js):
            result.append((page_name, data_js))
    return result


# ─── CLI ──────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description='Parse Axure data.js files to extract hidden elements, connectors, and interactions'
    )
    parser.add_argument('--dir', required=True, help='Axure export directory path')
    parser.add_argument('--page', default=None,
                        help='Page name to parse (omit for all pages with --all)')
    parser.add_argument('--all', action='store_true', help='Parse all pages')
    parser.add_argument('--output', default=None, help='Output JSON file path')
    parser.add_argument('--summary', action='store_true',
                        help='Print summary only, no full JSON')
    args = parser.parse_args()

    prototype_dir = args.dir
    if not os.path.isdir(prototype_dir):
        print(f'Error: directory not found: {prototype_dir}')
        return

    if args.page:
        # 单页模式
        data_js = os.path.join(prototype_dir, 'files', args.page, 'data.js')
        if not os.path.isfile(data_js):
            print(f'Error: data.js not found at {data_js}')
            return
        result = {args.page: analyze_page(data_js)}
    elif args.all:
        # 全部页面模式
        pages = find_data_js_files(prototype_dir)
        if not pages:
            print(f'Error: no data.js files found under {prototype_dir}/files/')
            return
        result = {}
        for page_name, data_js in pages:
            r = analyze_page(data_js)
            result[page_name] = r
            status = (f"widgets={r.get('widget_count', '?')} "
                      f"hidden={r.get('hidden_count', 0)} "
                      f"connectors={r.get('connector_count', 0)} "
                      f"pink={r.get('pink_connector_count', 0)} "
                      f"interactions={r.get('interaction_count', 0)}")
            marker = ' ← has data' if any([
                r.get('hidden_count', 0),
                r.get('connector_count', 0),
                r.get('interaction_count', 0),
            ]) else ''
            print(f'[OK] {page_name}: {status}{marker}')
    else:
        parser.print_help()
        return

    # 汇总统计
    total_widgets = sum(v.get('widget_count', 0) for v in result.values())
    total_hidden = sum(v.get('hidden_count', 0) for v in result.values())
    total_connectors = sum(v.get('connector_count', 0) for v in result.values())
    total_pink = sum(v.get('pink_connector_count', 0) for v in result.values())
    total_interactions = sum(v.get('interaction_count', 0) for v in result.values())

    print(f'\nPages: {len(result)} | Widgets: {total_widgets} | '
          f'Hidden: {total_hidden} | Connectors: {total_connectors} '
          f'(pink: {total_pink}) | Interactions: {total_interactions}')

    if not args.summary:
        output_path = args.output or os.path.join(prototype_dir, 'axure_page_data.json')
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        print(f'Output: {output_path}')


if __name__ == '__main__':
    main()
