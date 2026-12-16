# -*- coding: utf-8 -*-
"""
Axure 连线分析脚本
对 parse_page_data.py 的输出进行粉红色连线分析，推断交互关系。

功能：
  - 识别粉红色连线 (#EC808D)
  - 通过端点坐标推断连接的源/目标 widget
  - 关联交互事件 (interactionMap)
  - 输出增强的连线数据

用法:
  python analyze_connectors.py --input <parse_page_data输出.json> [--output <output.json>]

依赖: 仅 Python 标准库
"""

import json
import argparse
import os


# ─── 坐标计算辅助函数 ───────────────────────────────────────

def point_in_box(px, py, box, tolerance=5):
    """
    判断点 (px, py) 是否在 box 的矩形范围内（含容差）。
    box: {x, y, width, height}
    """
    if not all(k in box for k in ('x', 'y', 'width', 'height')):
        return False
    
    x, y, w, h = box['x'], box['y'], box['width'], box['height']
    return (x - tolerance <= px <= x + w + tolerance and
            y - tolerance <= py <= y + h + tolerance)


def boxes_overlap(box1, box2):
    """判断两个矩形框是否有重叠"""
    if not all(k in box1 for k in ('x', 'y', 'width', 'height')):
        return False
    if not all(k in box2 for k in ('x', 'y', 'width', 'height')):
        return False
    
    x1, y1, w1, h1 = box1['x'], box1['y'], box1['width'], box1['height']
    x2, y2, w2, h2 = box2['x'], box2['y'], box2['width'], box2['height']
    
    return not (x1 + w1 < x2 or x2 + w2 < x1 or y1 + h1 < y2 or y2 + h2 < y1)


# ─── 端点坐标提取 ───────────────────────────────────────────

def extract_endpoints(connector):
    """
    从 connector dict 中提取两个端点坐标。
    优先使用 endPoint1/endPoint2，否则根据 x,y,width,height 推断。
    返回 ((x1, y1), (x2, y2)) 或 (None, None)
    """
    ep1 = connector.get('endPoint1')
    ep2 = connector.get('endPoint2')
    
    if isinstance(ep1, dict) and isinstance(ep2, dict):
        if 'x' in ep1 and 'y' in ep1 and 'x' in ep2 and 'y' in ep2:
            return (ep1['x'], ep1['y']), (ep2['x'], ep2['y'])
    
    # 备用：用矩形的两个对角点
    if all(k in connector for k in ('x', 'y', 'width', 'height')):
        x, y, w, h = connector['x'], connector['y'], connector['width'], connector['height']
        return (x, y), (x + w, y + h)
    
    return None, None


# ─── 连接关系推断 ───────────────────────────────────────────

def find_widgets_at_point(px, py, all_widgets, tolerance=10):
    """
    找到坐标 (px, py) 附近的所有 widget（按 array_index 降序排列）。
    返回 widget 列表，索引大的在前（渲染层级更高）。
    """
    candidates = []
    for w in all_widgets:
        if point_in_box(px, py, w, tolerance):
            candidates.append(w)
    
    # 按 array_index 降序排序（索引大的在上层）
    candidates.sort(key=lambda w: w.get('array_index', -1), reverse=True)
    return candidates


def infer_connector_relationship(connector, all_widgets, interactions, tolerance=10):
    """
    推断连线的源 widget 和目标 widget，关联交互事件。
    
    算法（基于验证报告第3.5节）：
      1. 提取连线端点坐标
      2. 找到源端点覆盖的所有 widget（按 z-order 排序）
      3. 最上层 widget = 标记元素（半透明矩形）
      4. 次上层 widget = 实际被标注的 UI 元素
      5. 找到目标端点覆盖的 widget
      6. 关联源 widget 的 interactionMap
    
    返回:
      {
        'connector': <原连线信息>,
        'source_point': (x, y),
        'target_point': (x, y),
        'overlay_widget': <标记元素>,
        'trigger_widget': <实际UI元素>,
        'target_widget': <目标元素>,
        'interaction': <关联的交互事件>,
        'confidence': 'high' | 'medium' | 'low'
      }
    """
    ep1, ep2 = extract_endpoints(connector)
    if ep1 is None or ep2 is None:
        return {
            'connector': connector,
            'error': 'Cannot extract endpoints',
            'confidence': 'none'
        }
    
    # 源端点候选
    source_candidates = find_widgets_at_point(ep1[0], ep1[1], all_widgets, tolerance)
    # 目标端点候选
    target_candidates = find_widgets_at_point(ep2[0], ep2[1], all_widgets, tolerance)
    
    # 排除连线自身
    conn_id = connector.get('id')
    source_candidates = [w for w in source_candidates if w.get('id') != conn_id]
    target_candidates = [w for w in target_candidates if w.get('id') != conn_id]
    
    result = {
        'connector': connector,
        'source_point': {'x': ep1[0], 'y': ep1[1]},
        'target_point': {'x': ep2[0], 'y': ep2[1]},
        'overlay_widget': None,
        'trigger_widget': None,
        'target_widget': None,
        'interaction': None,
        'confidence': 'low'
    }
    
    # 源端分析
    if len(source_candidates) >= 2:
        # 最上层 = 标记元素
        overlay = source_candidates[0]
        # 次上层 = 被标注的 UI 元素
        trigger = source_candidates[1]
        
        result['overlay_widget'] = _widget_minimal(overlay)
        result['trigger_widget'] = _widget_minimal(trigger)
        result['confidence'] = 'medium'
        
        # 查找 trigger widget 的交互事件
        trigger_id = trigger.get('id')
        for inter in interactions:
            if inter.get('widget_id') == trigger_id:
                result['interaction'] = inter
                result['confidence'] = 'high'
                break
    elif len(source_candidates) == 1:
        # 只有一个候选，可能是实际 UI 元素
        trigger = source_candidates[0]
        result['trigger_widget'] = _widget_minimal(trigger)
        result['confidence'] = 'low'
        
        # 查找交互事件
        trigger_id = trigger.get('id')
        for inter in interactions:
            if inter.get('widget_id') == trigger_id:
                result['interaction'] = inter
                result['confidence'] = 'medium'
                break
    
    # 目标端分析
    if len(target_candidates) > 0:
        # 最上层作为目标
        target = target_candidates[0]
        result['target_widget'] = _widget_minimal(target)
        if result['confidence'] == 'medium':
            result['confidence'] = 'high'
    
    return result


def _widget_minimal(w):
    """提取 widget 的精简信息"""
    return {
        'id': w.get('id'),
        'label': w.get('label', ''),
        'type': w.get('type'),
        'friendlyType': w.get('friendlyType'),
        'x': w.get('x'),
        'y': w.get('y'),
        'width': w.get('width'),
        'height': w.get('height'),
        'opacity': w.get('opacity'),
        'array_index': w.get('array_index'),
    }


# ─── 重建全量 widget 列表（用于坐标查询）──────────────────────

def rebuild_all_widgets(page_data):
    """
    从 parse_page_data 输出中重建全量 widget 列表（用于坐标查询）。
    需要从隐藏元素、连线等分类中合并，并补充缺失的坐标字段。
    
    注意：parse_page_data 只输出了分类后的摘要，没有保存完整的 widget 列表。
    这里只能用已有的 hidden_elements、connectors、interactions 重建部分列表。
    理想情况下 parse_page_data 应该输出 all_widgets 字段。
    
    备用策略：从 hidden_elements 和 connectors 合并，补充 interactions 中的坐标。
    """
    all_widgets = []
    seen_ids = set()
    
    # 从 hidden_elements 添加
    for w in page_data.get('hidden_elements', []):
        wid = w.get('id')
        if wid and wid not in seen_ids:
            all_widgets.append(w)
            seen_ids.add(wid)
    
    # 从 connectors 添加
    for w in page_data.get('connectors', []):
        wid = w.get('id')
        if wid and wid not in seen_ids:
            all_widgets.append(w)
            seen_ids.add(wid)
    
    # 从 interactions 添加（作为补充）
    for inter in page_data.get('interactions', []):
        wid = inter.get('widget_id')
        if wid and wid not in seen_ids:
            # 从 interaction 数据构造一个伪 widget
            pseudo = {
                'id': wid,
                'label': inter.get('label', ''),
                'x': inter.get('x'),
                'y': inter.get('y'),
                'width': inter.get('width'),
                'height': inter.get('height'),
                'type': inter.get('type'),
                'friendlyType': inter.get('friendlyType'),
                'array_index': inter.get('array_index'),
            }
            all_widgets.append(pseudo)
            seen_ids.add(wid)
    
    return all_widgets


# ─── 主分析入口 ──────────────────────────────────────────────

def analyze_connectors(input_data):
    """
    对 parse_page_data 输出进行连线分析。
    input_data: {page_name: {hidden_elements, connectors, interactions, ...}, ...}
    返回: {page_name: {enhanced_connectors: [...], pink_analysis: {...}}, ...}
    """
    result = {}
    
    for page_name, page_data in input_data.items():
        if not isinstance(page_data, dict):
            continue
        
        if 'error' in page_data:
            result[page_name] = {'error': page_data['error']}
            continue
        
        connectors = page_data.get('connectors', [])
        interactions = page_data.get('interactions', [])
        
        # 重建 widget 列表
        all_widgets = rebuild_all_widgets(page_data)
        
        # 筛选粉红色连线
        pink_connectors = [c for c in connectors if c.get('is_pink')]
        
        # 对每条粉红色连线推断关系
        enhanced = []
        for pc in pink_connectors:
            rel = infer_connector_relationship(pc, all_widgets, interactions, tolerance=10)
            enhanced.append(rel)
        
        # 统计
        high_conf = sum(1 for e in enhanced if e.get('confidence') == 'high')
        medium_conf = sum(1 for e in enhanced if e.get('confidence') == 'medium')
        low_conf = sum(1 for e in enhanced if e.get('confidence') == 'low')
        
        result[page_name] = {
            'total_connectors': len(connectors),
            'pink_connectors': len(pink_connectors),
            'enhanced_connectors': enhanced,
            'confidence_stats': {
                'high': high_conf,
                'medium': medium_conf,
                'low': low_conf,
            }
        }
    
    return result


# ─── CLI ──────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description='Analyze Axure pink connectors and infer interaction relationships'
    )
    parser.add_argument('--input', required=True,
                        help='Input JSON from parse_page_data.py')
    parser.add_argument('--output', default=None,
                        help='Output JSON file path')
    parser.add_argument('--summary', action='store_true',
                        help='Print summary only')
    args = parser.parse_args()
    
    with open(args.input, 'r', encoding='utf-8') as f:
        input_data = json.load(f)
    
    result = analyze_connectors(input_data)
    
    # 打印摘要
    for page_name, analysis in result.items():
        if 'error' in analysis:
            print(f'[SKIP] {page_name}: {analysis["error"]}')
            continue
        
        stats = analysis.get('confidence_stats', {})
        pink_count = analysis.get('pink_connectors', 0)
        print(f'[OK] {page_name}: {pink_count} pink connectors → '
              f'high={stats.get("high", 0)} '
              f'medium={stats.get("medium", 0)} '
              f'low={stats.get("low", 0)}')
    
    total_pink = sum(a.get('pink_connectors', 0) for a in result.values() if isinstance(a, dict))
    total_high = sum(a.get('confidence_stats', {}).get('high', 0) for a in result.values() if isinstance(a, dict))
    print(f'\nTotal pink connectors: {total_pink}, High confidence: {total_high}')
    
    if not args.summary:
        output_path = args.output or args.input.replace('.json', '_connectors.json')
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        print(f'Output: {output_path}')


if __name__ == '__main__':
    main()
