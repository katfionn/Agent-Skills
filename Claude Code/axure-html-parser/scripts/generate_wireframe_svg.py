# -*- coding: utf-8 -*-
"""
Axure 线框图 SVG 生成脚本
从 data.js 提取 widget 布局，生成可供多模态 AI 阅读的 SVG 线框图。

特点：
- 纯 Python 标准库，无需任何第三方包
- 保留真实像素坐标（1:1 缩放）
- 颜色从 data.js 的 style.foreGroundFill.color 读取
- 隐藏元素用虚线框标注
- 生成 SVG + 结构化 JSON 两种格式

用法:
  python generate_wireframe_svg.py --dir <prototype-dir> --page <pageName>
  python generate_wireframe_svg.py --dir <prototype-dir> --all --output-dir <outdir>
  python generate_wireframe_svg.py --dir <prototype-dir> --page <pageName> --scale 0.5
"""

import os, sys, re, json, argparse, xml.etree.ElementTree as ET
from html.parser import HTMLParser


# ─── 解析工具（复用 parse_page_data.py 的核心逻辑）───────────

def _rs(text, pos):
    """读取字符串字面量"""
    q = text[pos]; pos += 1; parts = []; n = len(text)
    while pos < n:
        c = text[pos]
        if c == '\\':
            pos += 1
            if pos >= n: break
            e = text[pos]
            if e == 'u' and pos + 4 < n:
                try: parts.append(chr(int(text[pos+1:pos+5], 16))); pos += 5; continue
                except: pass
            parts.append({'n': '\n', 't': '\t', 'r': '\r'}.get(e, e)); pos += 1
        elif c == q: pos += 1; break
        else: parts.append(c); pos += 1
    return ''.join(parts), pos


def _fse(content, start):
    """找语句结束分号"""
    pos, n, d = start, len(content), 0
    while pos < n:
        c = content[pos]
        if c in ('"', "'"): _, pos = _rs(content, pos)
        elif c in ('(', '['): d += 1; pos += 1
        elif c in (')', ']'): d -= 1; pos += 1
        elif c == ';' and d == 0: return pos
        else: pos += 1
    return pos


def _fpe(text):
    """找 _() 的匹配右括号"""
    d = 1; pos = 2; n = len(text)
    while pos < n:
        c = text[pos]
        if c in ('"', "'"): _, pos = _rs(text, pos)
        elif c in ('(', '['): d += 1; pos += 1
        elif c == ')':
            d -= 1
            if d == 0: return pos
            pos += 1
        elif c == ']': d -= 1; pos += 1
        else: pos += 1
    return n


def _fbe(text, start):
    """找 [...] 的匹配右括号"""
    d = 0; pos = start; n = len(text)
    while pos < n:
        c = text[pos]
        if c in ('"', "'"): _, pos = _rs(text, pos)
        elif c in ('[', '('): d += 1; pos += 1
        elif c == ']':
            d -= 1
            if d == 0: return pos
            pos += 1
        elif c == ')': d -= 1; pos += 1
        else: pos += 1
    return pos


def _split(text):
    """按顶层逗号分割 token"""
    toks = []; curr = 0; d = 0; pos = 0; n = len(text)
    while pos < n:
        c = text[pos]
        if c in ('"', "'"): _, pos = _rs(text, pos)
        elif c in ('(', '['): d += 1; pos += 1
        elif c in (')', ']'): d -= 1; pos += 1
        elif c == ',' and d == 0:
            toks.append(text[curr:pos].strip()); curr = pos + 1; pos += 1
        else: pos += 1
    last = text[curr:].strip()
    if last: toks.append(last)
    return toks


def _resolve(tok, vm):
    tok = tok.strip()
    if not tok: return None
    if tok[0] in ('"', "'"): v, _ = _rs(tok, 0); return v
    if tok.startswith('_('): return _parse_obj(tok, vm)
    if tok.startswith('['): return _parse_arr(tok, vm)
    if re.match(r'^0[xX][0-9a-fA-F]+$', tok): return int(tok, 16)
    if re.match(r'^-?[0-9]+(?:\.[0-9]+)?$', tok):
        return float(tok) if '.' in tok else int(tok)
    if tok == 'true': return True
    if tok == 'false': return False
    if tok in ('null', 'undefined'): return None
    if re.match(r'^[a-zA-Z_$][a-zA-Z0-9_$]*$', tok): return vm.get(tok)
    return tok


def _parse_obj(text, vm):
    e = _fpe(text); inner = text[2:e]; toks = _split(inner); result = {}
    for i in range(0, len(toks) - 1, 2):
        k = vm.get(toks[i].strip(), toks[i].strip())
        if isinstance(k, str): result[k] = _resolve(toks[i + 1], vm)
    return result


def _parse_arr(text, vm):
    e = _fbe(text, 0); inner = text[1:e]
    return [_resolve(t, vm) for t in _split(inner) if t.strip()]


def extract_vm(content):
    vm = {}; pos = 0; n = len(content)
    while pos < n:
        m = re.search(r'\bvar\s+', content[pos:])
        if not m: break
        bs = pos + m.end(); pos = pos + m.start() + 1
        if re.match(r'[a-zA-Z_$][a-zA-Z0-9_$]*\s*=\s*function', content[bs:bs + 40]): continue
        e = _fse(content, bs)
        blk = content[bs:e]
        if 'function' not in blk:
            _parse_vm_block(blk, vm)
    return vm


def _parse_vm_block(block, vm):
    pos = 0; n = len(block)
    while pos < n:
        while pos < n and block[pos] in ' \t\n\r': pos += 1
        if pos >= n: break
        nm = re.match(r'([a-zA-Z_$][a-zA-Z0-9_$]*)', block[pos:])
        if not nm:
            nc = block.find(',', pos); pos = nc + 1 if nc != -1 else n; continue
        k = nm.group(1); pos += len(k)
        while pos < n and block[pos] in ' \t\n\r': pos += 1
        if pos >= n or block[pos] != '=':
            nc = block.find(',', pos); pos = nc + 1 if nc != -1 else n; continue
        pos += 1
        while pos < n and block[pos] in ' \t\n\r': pos += 1
        v, pos = _read_scalar(block, pos); vm[k] = v
        while pos < n and block[pos] in ' \t\n\r': pos += 1
        if pos < n and block[pos] == ',': pos += 1


def _read_scalar(text, pos):
    n = len(text)
    if pos >= n: return None, pos
    c = text[pos]
    if c in ('"', "'"): return _rs(text, pos)
    if text[pos:pos + 4] == 'new ':
        p2 = text.find('(', pos)
        if p2 != -1:
            d = 0; e = p2
            while e < n:
                if text[e] == '(': d += 1
                elif text[e] == ')':
                    d -= 1
                    if d == 0: return text[pos:e + 1], e + 1
                e += 1
        return None, pos
    hm = re.match(r'0[xX][0-9a-fA-F]+', text[pos:])
    if hm: return int(hm.group(0), 16), pos + len(hm.group(0))
    nm = re.match(r'-?[0-9]+(?:\.[0-9]+)?', text[pos:])
    if nm:
        s = nm.group(0); return (float(s) if '.' in s else int(s)), pos + len(s)
    for kw, val in [('true', True), ('false', False), ('null', None), ('undefined', None)]:
        if text[pos:pos + len(kw)] == kw:
            nxt = pos + len(kw)
            if nxt >= n or not (text[nxt].isalnum() or text[nxt] == '_'): return val, nxt
    return None, pos + 1


def load_widgets(data_js_path):
    """读取 data.js，返回完整 widget 列表（含 style.location/size）"""
    with open(data_js_path, encoding='utf-8', errors='replace') as f:
        content = f.read()
    vm = extract_vm(content)
    obj_var = next((k for k, v in vm.items() if v == 'objects'), None)
    if not obj_var:
        return [], vm
    m = re.search(re.escape(obj_var) + r'\s*,\s*\[', content)
    if not m:
        return [], vm
    arr_start = content.find('[', m.start())
    arr_end = _fbe(content, arr_start)
    array_txt = content[arr_start + 1:arr_end]
    widget_txts = _split(array_txt)
    widgets = []
    for idx, wt in enumerate(widget_txts):
        if wt.startswith('_('):
            w = _parse_obj(wt, vm)
            if w:
                w['_array_index'] = idx
                widgets.append(w)
    return widgets, vm


# ─── 从 HTML 提取文字内容 ────────────────────────────────────

class _TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_td = False; self.current_id = None
        self.in_span = False; self.data = {}; self.parts = []

    def handle_starttag(self, tag, attrs):
        ad = dict(attrs)
        eid = ad.get('id', '')
        if tag == 'div' and eid.endswith('_text'):
            self.in_td = True; self.current_id = eid[:-5]; self.parts = []
        if self.in_td and tag == 'span': self.in_span = True

    def handle_endtag(self, tag):
        if tag == 'span': self.in_span = False
        if tag == 'div' and self.in_td:
            self.in_td = False
            txt = ''.join(self.parts).strip()
            if txt and self.current_id: self.data[self.current_id] = txt

    def handle_data(self, data):
        if self.in_span and self.in_td:
            s = data.strip()
            if s: self.parts.append(s)


def load_html_texts(html_path):
    """从 HTML 提取 {widget_id: text} 映射（uXXXX 格式）"""
    try:
        with open(html_path, encoding='utf-8', errors='replace') as f:
            html = f.read()
    except Exception:
        return {}
    te = _TextExtractor()
    te.feed(html)
    return te.data


# ─── Widget 属性提取 ─────────────────────────────────────────

def _get_pos(w):
    """提取 (x, y, width, height)"""
    s = w.get('style') or {}
    loc = s.get('location') or {}
    sz = s.get('size') or {}
    x = loc.get('x') if isinstance(loc, dict) else None
    y = loc.get('y') if isinstance(loc, dict) else None
    ww = sz.get('width') if isinstance(sz, dict) else None
    hh = sz.get('height') if isinstance(sz, dict) else None
    return x, y, ww, hh


def _get_fill_color(w):
    """提取填充颜色，返回 CSS #RRGGBB 字符串"""
    s = w.get('style') or {}
    ff = s.get('foreGroundFill') or {}
    if not isinstance(ff, dict): return None
    color = ff.get('color')
    if not isinstance(color, int): return None
    # ARGB → RGB
    r = (color >> 16) & 0xFF
    g = (color >> 8) & 0xFF
    b = color & 0xFF
    return '#{:02X}{:02X}{:02X}'.format(r, g, b)


def _get_border_color(w):
    s = w.get('style') or {}
    bf = s.get('borderFill') or {}
    if not isinstance(bf, dict): return None
    color = bf.get('color')
    if not isinstance(color, int): return None
    r = (color >> 16) & 0xFF
    g = (color >> 8) & 0xFF
    b = color & 0xFF
    return '#{:02X}{:02X}{:02X}'.format(r, g, b)


# Widget type → (default_fill, default_stroke, label_prefix)
WIDGET_STYLES = {
    'connector':      ('#999999', '#666666', '→'),
    'dynamicPanel':   ('#EDF5FF', '#7B94C4', '⊞'),
    'button':         ('#4A90D9', '#2E6DB4', '▶'),
    'inputText':      ('#FFFFFF', '#BBBBBB', '✎'),
    'checkbox':       ('#FFFFFF', '#888888', '☐'),
    'radioButton':    ('#FFFFFF', '#888888', '○'),
    'dropList':       ('#FFFFFF', '#BBBBBB', '▼'),
    'image':          ('#F0F0F0', '#CCCCCC', '🖼'),
    'table':          ('#FAFAFA', '#CCCCCC', '⊞'),
    'vectorShape':    ('#F5F5F5', '#CCCCCC', ''),
    '_default':       ('#F9F9F9', '#BBBBBB', ''),
}

FRIENDLY_TO_TYPE = {
    '连接': 'connector', '动态面板': 'dynamicPanel', '按钮': 'button',
    '文本框': 'inputText', '复选框': 'checkbox', '单选按钮': 'radioButton',
    '下拉列表': 'dropList', '图片': 'image', '表格': 'table', '矩形': 'vectorShape',
    '组合': 'vectorShape', '文字': 'vectorShape',
}


def _widget_style(w):
    t = w.get('type') or FRIENDLY_TO_TYPE.get(w.get('friendlyType', ''), '_default')
    return WIDGET_STYLES.get(t, WIDGET_STYLES['_default'])


# ─── SVG 生成 ────────────────────────────────────────────────

def generate_svg(widgets, html_texts, scale=1.0, page_name=''):
    """生成 SVG 线框图"""
    # 计算画布尺寸
    xs, ys = [], []
    for w in widgets:
        x, y, ww, hh = _get_pos(w)
        if all(v is not None for v in (x, y, ww, hh)):
            xs.extend([x, x + ww]); ys.extend([y, y + hh])

    canvas_w = int((max(xs) if xs else 1440) * scale) + 20
    canvas_h = int((max(ys) if ys else 900) * scale) + 20

    # XML 命名空间
    ET.register_namespace('', 'http://www.w3.org/2000/svg')
    svg = ET.Element('svg', {
        'xmlns': 'http://www.w3.org/2000/svg',
        'width': str(canvas_w),
        'height': str(canvas_h),
        'viewBox': f'0 0 {canvas_w} {canvas_h}',
    })

    # 样式
    style_el = ET.SubElement(svg, 'style')
    style_el.text = (
        'text { font-family: "PingFang SC", "Microsoft YaHei", Arial, sans-serif; }'
        '.wlabel { font-size: 11px; fill: #333; pointer-events: none; }'
        '.wtype { font-size: 9px; fill: #888; }'
        '.hidden-box { stroke-dasharray: 6,3; }'
        '.connector-line { stroke-width: 1.5; fill: none; }'
        '.page-title { font-size: 16px; font-weight: bold; fill: #222; }'
    )

    # 页面标题
    if page_name:
        ET.SubElement(svg, 'text', {
            'x': '10', 'y': '16', 'class': 'page-title'
        }).text = page_name

    offset_y = 24 if page_name else 4

    # 按 array_index 排序（底层先画）
    sorted_widgets = sorted(widgets, key=lambda w: w.get('_array_index', 0))

    # 收集文字内容 (html_texts 的key是 uXXXX，data.js 的 id 是 UUID，无直接映射)
    # 此处预备一个顺序列表，用于后续按位置推断
    text_values = list(html_texts.values()) if html_texts else []
    text_idx = [0]  # mutable ref

    def _next_text():
        if text_idx[0] < len(text_values):
            t = text_values[text_idx[0]]; text_idx[0] += 1; return t
        return ''

    drawn = 0
    for w in sorted_widgets:
        x, y, ww, hh = _get_pos(w)
        if x is None or y is None or ww is None or hh is None:
            continue

        sx = int(x * scale) + 10
        sy = int(y * scale) + offset_y
        sw = max(int(ww * scale), 2)
        sh = max(int(hh * scale), 2)

        w_type = w.get('type', '') or ''
        friendly = w.get('friendlyType', '') or ''
        is_connector = (w_type == 'connector' or friendly == '连接')
        is_hidden = (w.get('visible') is False)
        label = w.get('label', '') or ''

        default_fill, default_stroke, prefix = _widget_style(w)
        fill_color = _get_fill_color(w) or default_fill
        border_color = _get_border_color(w) or default_stroke
        if is_connector: border_color = '#EC808D' if 'EC808D' in (border_color or '') else '#999999'

        # 绘制元素
        if is_connector:
            # 连线：画对角线
            line = ET.SubElement(svg, 'line', {
                'x1': str(sx), 'y1': str(sy),
                'x2': str(sx + sw), 'y2': str(sy + sh),
                'stroke': border_color,
                'class': 'connector-line',
            })
        else:
            attrs = {
                'x': str(sx), 'y': str(sy),
                'width': str(sw), 'height': str(sh),
                'fill': fill_color,
                'stroke': border_color,
                'stroke-width': '1',
                'rx': '2' if w_type in ('button', 'inputText', 'dropList') else '0',
            }
            if is_hidden:
                attrs['class'] = 'hidden-box'
                attrs['fill-opacity'] = '0.3'
            ET.SubElement(svg, 'rect', attrs)

            # 添加文字标签（如果足够大）
            if sw > 20 and sh > 10:
                text_y = sy + min(14, sh // 2 + 5)
                lbl = label or (friendly or w_type)[:8]
                if lbl:
                    t_el = ET.SubElement(svg, 'text', {
                        'x': str(sx + 3),
                        'y': str(text_y),
                        'class': 'wlabel',
                        'clip-path': f'url(#clip_{drawn})',
                    })
                    t_el.text = (prefix + lbl)[:20]

                # 类型标注（右下角小字）
                if sh > 20:
                    type_lbl = friendly or w_type
                    if type_lbl:
                        ET.SubElement(svg, 'text', {
                            'x': str(sx + sw - 2),
                            'y': str(sy + sh - 3),
                            'class': 'wtype',
                            'text-anchor': 'end',
                        }).text = type_lbl[:10]

            # clipPath for label overflow
            cp = ET.SubElement(svg, 'clipPath', {'id': f'clip_{drawn}'})
            ET.SubElement(cp, 'rect', {
                'x': str(sx), 'y': str(sy),
                'width': str(sw), 'height': str(sh),
            })

        drawn += 1

    # 旁注区：把 HTML 提取的文字内容列在 SVG 右侧
    if html_texts and canvas_w < 1800:
        note_x = canvas_w + 10
        note_svg_w = canvas_w + 260
        svg.set('width', str(note_svg_w))
        ET.SubElement(svg, 'rect', {
            'x': str(canvas_w), 'y': '0',
            'width': '250', 'height': str(canvas_h),
            'fill': '#FAFAFA', 'stroke': '#E0E0E0',
        })
        ET.SubElement(svg, 'text', {
            'x': str(note_x + 5), 'y': '18',
            'style': 'font-size:11px; font-weight:bold; fill:#444',
        }).text = 'Text Content'
        for i, (uid, txt) in enumerate(list(html_texts.items())[:40]):
            yp = 32 + i * 14
            if yp > canvas_h - 10: break
            ET.SubElement(svg, 'text', {
                'x': str(note_x + 5), 'y': str(yp),
                'style': 'font-size:10px; fill:#555',
            }).text = txt[:28]

    return ET.tostring(svg, encoding='unicode', xml_declaration=False)


# ─── JSON 结构化布局 ─────────────────────────────────────────

def generate_layout_json(widgets, html_texts, page_name=''):
    """生成结构化布局 JSON，供文本 AI 理解"""
    layout = []
    for w in sorted(widgets, key=lambda x: x.get('_array_index', 0)):
        x, y, ww, hh = _get_pos(w)
        entry = {
            'type': w.get('friendlyType') or w.get('type'),
            'label': w.get('label') or '',
            'visible': w.get('visible', True),
        }
        if x is not None: entry['x'] = x
        if y is not None: entry['y'] = y
        if ww is not None: entry['width'] = ww
        if hh is not None: entry['height'] = hh
        fill = _get_fill_color(w)
        if fill: entry['fill_color'] = fill
        # 交互
        im = w.get('interactionMap')
        if isinstance(im, dict) and im:
            entry['has_interactions'] = list(im.keys())
        layout.append(entry)

    return {
        'page': page_name,
        'widget_count': len(layout),
        'text_content': list(html_texts.values()) if html_texts else [],
        'layout': layout,
    }


# ─── 单页处理 ────────────────────────────────────────────────

def process_page(prototype_dir, page_name, output_dir, scale=1.0):
    data_js = os.path.join(prototype_dir, 'files', page_name, 'data.js')
    html_path = os.path.join(prototype_dir, page_name + '.html')

    if not os.path.isfile(data_js):
        print(f'  SKIP {page_name}: data.js not found')
        return

    widgets, vm = load_widgets(data_js)
    html_texts = load_html_texts(html_path) if os.path.isfile(html_path) else {}

    positioned = sum(1 for w in widgets if all(v is not None for v in _get_pos(w)))
    print(f'  {page_name}: {len(widgets)} widgets, {positioned} positioned, '
          f'{len(html_texts)} text items')

    if positioned == 0:
        print(f'    WARNING: no positioned widgets, skipping SVG')
        return

    os.makedirs(output_dir, exist_ok=True)

    # SVG
    svg_content = generate_svg(widgets, html_texts, scale=scale, page_name=page_name)
    safe_name = re.sub(r'[^\w\u4e00-\u9fff\-]', '_', page_name)
    svg_path = os.path.join(output_dir, safe_name + '.svg')
    with open(svg_path, 'w', encoding='utf-8') as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n')
        f.write(svg_content)
    print(f'    → SVG: {svg_path}')

    # JSON
    layout = generate_layout_json(widgets, html_texts, page_name)
    json_path = os.path.join(output_dir, safe_name + '_layout.json')
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(layout, f, ensure_ascii=False, indent=2)
    print(f'    → JSON: {json_path}')


# ─── CLI ─────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description='Generate SVG wireframes from Axure data.js'
    )
    parser.add_argument('--dir', required=True, help='Axure export directory')
    parser.add_argument('--page', default=None, help='Single page name')
    parser.add_argument('--all', action='store_true', help='Process all pages')
    parser.add_argument('--output-dir', default=None, help='Output directory')
    parser.add_argument('--scale', type=float, default=1.0,
                        help='Scale factor (0.5 = half size, useful for large pages)')
    args = parser.parse_args()

    if not os.path.isdir(args.dir):
        print(f'Error: {args.dir} not found')
        return

    out_dir = args.output_dir or os.path.join(args.dir, 'wireframes')

    if args.page:
        process_page(args.dir, args.page, out_dir, args.scale)
    elif args.all:
        files_dir = os.path.join(args.dir, 'files')
        if not os.path.isdir(files_dir):
            print(f'Error: {files_dir} not found')
            return
        pages = sorted(os.listdir(files_dir))
        print(f'Processing {len(pages)} pages...')
        for page in pages:
            if os.path.isfile(os.path.join(files_dir, page, 'data.js')):
                process_page(args.dir, page, out_dir, args.scale)
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
