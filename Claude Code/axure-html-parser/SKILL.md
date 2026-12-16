---
name: axure-html-parser
display_name: Axure HTML原型解析器
description: >
  Axure 原型解析主入口。从 Axure 导出的 HTML 目录中提取业务信息，根据 Agent 视觉能力路由到合适的子技能。
  TRIGGER when: 用户提供 Axure 导出的 HTML 目录路径，要求"解析 Axure""提取原型内容""从原型提取文本""Axure HTML 提取""解析原型页面"；
  或用户在 AI 规范化流程中提到需要从 Axure 原型获取功能细节。
  DO NOT TRIGGER when: 用户要打开/预览 Axure 原型（用浏览器）；用户要编辑 Axure 源文件(.rp)；
  用户只是提到 Axure 但不需要提取内容；用户上传的是 Axure 云链接而非本地 HTML 导出文件。
---

# Axure HTML 原型解析器

## 概述

Axure 原型信息提取的统一入口。根据任务类型和当前 Agent 视觉能力，调用对应子技能完成工作。

## 子技能分工

| 子技能 | 触发场景 | 核心脚本 | 路径 |
|--------|---------|---------|---------|
| **axure-text-extractor** | 提取文字内容、解析站点地图、关键词搜索 | `extract_axure.py` `parse_sitemap.py` `search_pages.py` | ./skills |
| **axure-data-parser** | 解析隐藏元素、连线、交互事件（data.js） | `parse_page_data.py` `analyze_connectors.py` | ./skills |
| **axure-wireframe** | 生成线框图/截图/Mermaid流程图 | `generate_screenshot.py` `generate_wireframe_svg.py` `generate_page_flow.py` | ./skills |

所有脚本统一存放于：`scripts/`（本目录下）

---

## 视觉能力路由

> 视觉能力是**可选增强**，不是前置条件。无视觉能力时自动降级，SKILL 始终正常完成执行。

```
检测顺序（高优先级在前）：

1. AXURE_OUTPUT_MODE=vision|svg|text  → 显式指定，直接执行
2. AXURE_AGENT_HAS_VISION=1           → 调用 axure-wireframe（截图路径）
3. AXURE_VISION_MODEL=<model_id>      → 调用 axure-wireframe（SVG 路径）
4. 以上均未设置                        → 降级：axure-text-extractor + axure-data-parser
                                          + axure-wireframe（Mermaid 兜底）
```

**环境变量设置示例：**

```bash
export AXURE_AGENT_HAS_VISION=1           # Agent 自身有视觉
export AXURE_VISION_MODEL=claude-opus-4-8  # 有视觉子模型
export AXURE_OUTPUT_MODE=text              # 强制文本模式
```

---

## 典型任务编排

### 任务：全面解析一个原型目录

```bash
# 1. 文本内容（始终执行）
python scripts/extract_axure.py --dir "<dir>" --output texts.json
python scripts/parse_sitemap.py --dir "<dir>"

# 2. 数据结构（始终执行）
python scripts/parse_page_data.py --dir "<dir>" --all --output page_data.json

# 3. 可视化（按视觉路由选择一条）
## 有视觉 → 截图
python scripts/generate_screenshot.py --dir "<dir>" --all
## 有视觉子模型 → SVG
python scripts/generate_wireframe_svg.py --dir "<dir>" --all --scale 0.5
## 无视觉 → Mermaid
python scripts/generate_page_flow.py --dir "<dir>" --interactions
```

---

## 支持文件

**脚本（`scripts/`）：**

| 文件 | 所属子技能 | 额外依赖 |
|------|----------|---------|
| `extract_axure.py` | axure-text-extractor | 无 |
| `parse_sitemap.py` | axure-text-extractor | 无 |
| `search_pages.py` | axure-text-extractor | 无 |
| `parse_page_data.py` | axure-data-parser | 无 |
| `analyze_connectors.py` | axure-data-parser | 无 |
| `generate_wireframe_svg.py` | axure-wireframe | 无 |
| `generate_page_flow.py` | axure-wireframe | 无 |
| `generate_screenshot.py` | axure-wireframe | `playwright`（可选） |

**参考文档（`references/`）：**
- `axure-export-structure.md` — Axure 导出文件结构详解
- `datajs-parsing-guide.md` — data.js 解析逻辑参考（含 47 页验证数据）
