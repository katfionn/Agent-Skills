# Axure data.js 解析——隐藏元素、连线交互与层级关系

> **定位**：本文件是 `axure-html-parser` 技能扩展的实施逻辑参考，描述 `files/<pageName>/data.js` 的数据模型、解析策略和关键发现。**已实现**于 `scripts/parse_page_data.py` 和 `scripts/analyze_connectors.py`。

---

## 1. 扩展目标

在现有文本提取能力（`extract_axure.py` 解析根目录 `.html`）基础上，新增四个能力：

| 能力 | 说明 | 数据来源 | 实现脚本 |
|------|------|---------|---------|
| 隐藏元素识别 | 找出 Axure 编辑器中设为"隐藏"的 widget | `files/<pageName>/data.js` | `parse_page_data.py` |
| 连线识别 | 识别连线元素（type=connector）| `files/<pageName>/data.js` | `parse_page_data.py` |
| 粉红色连线交互解析 | 解析用 `#EC808D` 标记的连线，推断"点击 A → 跳转 B"交互 | `files/<pageName>/data.js` | `analyze_connectors.py` |
| 交互事件解析 | 提取 widget 的 interactionMap（onClick/linkWindow/fadeWidget 等）| `files/<pageName>/data.js` | `parse_page_data.py` |

---

## 2. data.js 文件结构

### 2.1 整体结构（已验证，47 个页面一致）

```javascript
$axure.loadCurrentPage(
(function() {
    var _ = function() { var r={},a=arguments; for(var i=0; i<a.length; i+=2) r[a[i]]=a[i+1]; return r; }
    var _creator = function() { return _(b,c,d,e,f,...); };
    var b="url",c="按钮管理.html",d="generationDate",e=new Date(...),...;
    return _creator();
})());
```

**三段式结构**：

| 段 | 位置 | 内容 |
|----|------|------|
| `_()` 函数定义 | IIFE 体开头 | 将参数列表解析为 key-value 对象 |
| `_creator` 函数定义 | 中间 | `return _(b,c,d,...)` — 用变量名构建对象树 |
| 变量定义块 | `_creator` 之后 | `var b=..., c=..., ...` — 所有变量名到实际值的映射 |

### 2.2 `_()` 函数的语义

```javascript
var _ = function() {
    var r={}, a=arguments;
    for(var i=0; i<a.length; i+=2) r[a[i]]=a[i+1];
    return r;
}
```

- 参数按 **key, value, key, value, ...** 交替排列
- key 是**变量名**（如 `b`, `c`, `d`），实际值从变量定义块获取
- value 也是**变量名或字面量**（如 `true`, `0xFFEC808D`, `"connector"`）
- 嵌套 `_()` 调用构建子对象树

### 2.3 变量定义块

格式：`var name1=value1,name2=value2,...;`

**关键约束**：
- 变量名每次导出都会变化（如 `bC` 在不同页面中可能是 `"layer"`、`"矩形"` 等不同值）
- **不能依赖变量名**，必须通过**值匹配**定位属性
- 变量定义块在 `_creator` 函数定义之后（`}; \n var b=...`）

---

## 3. Widget 数据模型

### 3.1 Widget 在对象树中的位置

```
_creator 返回的根对象
  └── bv (key="diagram")
       └── _(bw, [widgets...])  ← bw="objects"
             ├── _(bx, id, bz, label, v, type, bA, friendlyType, ...)
             ├── _(bx, id, bz, label, v, type, bA, friendlyType, ...)
             └── ...
```

### 3.2 Widget 的关键属性（通过值匹配定位）

| 属性 | 语义值 | 说明 | 值类型 |
|------|--------|------|--------|
| `id` | `"id"` | widget 唯一标识 | UUID 字符串 |
| `label` | `"label"` | widget 中文标签 | 字符串 |
| `type` | `"type"` | widget 类型键 | 变量名，指向 `"connector"` / `"dynamicPanel"` / `"vectorShape"` 等 |
| `friendlyType` | `"friendlyType"` | 类型中文名 | `"连接"` / `"动态面板"` / `"矩形"` / `"组合"` 等 |
| `visible` | `"visible"` | 可见性 | `true` / `false` |
| `opacity` | `"opacity"` | 不透明度 | `0` ~ `1` 的浮点数 |
| `layer` | `"layer"` | 层级键 | 变量名，指向 widget 所在的层级类型 |
| `objects` | `"objects"` | 子 widget 数组 | 数组（嵌套 `_()` 调用） |
| `x` | `"x"` | 横坐标 | 数字（像素） |
| `y` | `"y"` | 纵坐标 | 数字（像素） |
| `width` | `"width"` | 宽度 | 数字（像素） |
| `height` | `"height"` | 高度 | 数字（像素） |

### 3.3 连线（Connector）的额外属性

| 属性 | 语义值 | 说明 |
|------|--------|------|
| `borderFill` | `"borderFill"` | 边框颜色，粉红色为 `0xFFEC808D` |
| `connectorType` | `"connectorType"` | 连线类型标识 |
| `endPoint1` | 坐标相关 | 连线端点 1 坐标 |
| `endPoint2` | 坐标相关 | 连线端点 2 坐标 |
| `segmentPath` | SVG 路径 | 连线分段路径 |

---

## 4. 关键发现

### 4.0 交互事件结构（interactionMap）

**2026-07-29 新增验证数据**（基于 `内容管理` 页面）：

已确认的变量映射：
```
bu = "interactionMap"    // 交互事件映射
ht = "onClick"           // 点击事件
hF = "linkWindow"        // 打开链接
lZ = "fadeWidget"        // 显示/隐藏元件
nu = "setPanelState"     // 设置面板状态
hy = "cases"             // 用例列表
hD = "actions"           // 动作列表
hB = "caseColorHex"      // 用例颜色标记
```

交互事件结构示例：
```javascript
_(ht, _(hu, "onClick", hw, "Click时", hx, "单击时", hy, [
    _(hw, "", hz, "", hA, false, hB, "AB68FF", hD, [
        _(hE, hF, hw, "打开 在 当前窗口", hH, hI, hJ, "打开 在 当前窗口", hL, ...)
    ])
]))
// 等价于: onClick: { eventType:"onClick", cases:[{ caseColorHex:"AB68FF", actions:[{ action:"linkWindow", ... }] }] }
```

已验证的事件类型：
- `linkWindow`：打开链接/页面跳转
- `setPanelState`：动态面板状态切换
- `fadeWidget`：显示/隐藏元件（含动画）
- `show`/`hide`：直接显示/隐藏

**关键发现**：交互事件只在少数页面存在（验证数据中仅 `内容管理` 页面有 15 个）。连线本身**不绑定交互事件**，事件绑定在连线端点附近的 widget 上。

---

### 4.1 zIndex 不存在

**结论**：经过 47 个页面的验证，Axure 导出的 data.js 中**不包含 `zIndex` 属性**。

**层级机制**：widget 在 `objects` 数组中的**索引顺序**即渲染层级。数组后面的 widget 渲染在数组前面的 widget 之上（后渲染覆盖先渲染）。

**验证数据**：
- 47 个页面，0 个包含 `zIndex` 字符串
- 所有页面使用 `"layer"` 键（变量名不同：`bC`, `cA`, `cF`, `co`, `db`, `cC`, `cE`, `cJ`, `cS`, `ex` 等）
- `"visible"` 键相对稳定，大多数页面使用 `bE`

### 4.2 变量名不固定

**结论**：Axure 每次导出时变量名（如 `bC`, `bE`, `cZ`）会变化。

**应对策略**：解析时必须通过**值匹配**定位属性，不能依赖变量名。

**典型差异示例**：

| 属性 | 按钮管理页面 | 经典模式页面 | 客服配置页面 |
|------|-------------|-------------|-------------|
| layer key | `bC` | `co` | `ex` |
| visible key | `bE` | `bF` | `bF` |
| type key | `v` | `v` | `v` |
| vectorShape 值 | `bW` | `bD` | — |

### 4.3 粉红色连线是人为约定

**结论**：粉红色（`#EC808D` / `0xFFEC808D`）不是 Axure 原生语义，是设计师的人为约定。

**识别方式**：搜索 `borderFill` 值为 `0xFFEC808D` 的 widget。

**交互推断**：连线本身不绑定交互事件，事件绑定在 widget 上。需要启发式规则：
1. 找到粉红色连线
2. 通过连线端点坐标定位起始端和目标端 widget
3. 起始端 widget 覆盖的 UI 元素 = 被点击的元素
4. 目标端 widget 指向的页面 = 跳转目标

### 4.4 覆盖关系是平级 + 坐标重叠

**结论**：连线是独立的顶层 widget，不包含子 widget。覆盖关系通过**平级 widget + 数组顺序（隐式 z-order）+ 坐标重叠**实现。

**覆盖判断逻辑**：
1. 两个 widget 的坐标区域有重叠
2. 在数组中索引更大的 widget 覆盖索引更小的 widget
3. "最顶层下一层" = 在重叠区域内，索引最大的 widget 的下一个 widget

---

## 5. 解析策略

### 5.1 总体流程

```
输入: files/<pageName>/data.js
  │
  ├── 步骤1: 提取变量定义块
  │     └── 定位 var _creator 之后、return _creator() 之前的 var 声明
  │     └── 构建 name → value 映射表
  │
  ├── 步骤2: 解析对象树
  │     └── 提取 _creator 返回的 _() 调用链
  │     └── 递归解析 _() 调用，用变量映射表解析 key-value
  │
  ├── 步骤3: 提取 widget 列表
  │     └── 定位 "objects" 键对应的数组
  │     └── 遍历数组中的每个 _() 调用 = 一个 widget
  │     └── 为每个 widget 提取关键属性（id, label, type, visible, 坐标, 尺寸等）
  │
  ├── 步骤4: 识别隐藏元素
  │     └── 筛选 visible=false 的 widget
  │     └── 记录 id, label, 坐标, 尺寸
  │
  ├── 步骤5: 识别粉红色连线
  │     └── 筛选 type="connector" 且 borderFill=0xFFEC808D 的 widget
  │     └── 提取连线端点坐标
  │
  ├── 步骤6: 推断交互关系
  │     └── 对每条粉红色连线：
  │     │   ├── 通过端点坐标定位起始端和目标端 widget
  │     │   ├── 在起始端坐标区域内，找覆盖关系（数组顺序）
  │     │   └── 输出：被覆盖的 UI 元素 → 目标页面
  │     └── 输出交互关系列表
  │
  └── 步骤7: 输出结果
        └── JSON 格式，包含 hidden_elements, connectors, interactions 字段
```

### 5.2 变量映射表构建

**输入**：`var name1=value1,name2=value2,...;` 字符串

**解析要点**：
- value 可能是：字符串（`"..."`）、数字（`123`）、十六进制（`0xFF...`）、布尔（`true/false`）、`new Date(...)`、`null`、数组（`[...]`）
- 逗号分隔，但 value 内部的逗号不能误判为分隔符
- 注意 value 中的转义字符

**输出**：`{ name: value }` 映射表

### 5.3 对象树递归解析

**输入**：`_(b,c,d,e,f,_(g,h,i,_(j,k,l,k)),m,...)` 字符串

**解析要点**：
- `_(` 开始，匹配的 `)` 结束
- 嵌套 `_()` 调用需要递归解析
- 每个 `_()` 返回一个对象 `{ key1: value1, key2: value2, ... }`
- key 是变量名，用映射表解析为实际字符串
- value 是变量名或字面量，用映射表解析

**输出**：嵌套的 dict/list 结构

### 5.4 Widget 属性提取

**策略**：不依赖变量名，通过值匹配定位属性。

**方法**：
1. 遍历变量映射表，找到值为目标字符串的变量名
2. 在 widget 对象中查找该变量名对应的值
3. 用映射表解析该值

**示例**：
```
映射表: { bE: "visible", bF: true, bC: "layer", ... }
widget 对象: { bC: bD, bE: bF, ... }
→ 解析: { "layer": "styleType", "visible": true, ... }
```

### 5.5 隐藏元素识别

**筛选条件**：`visible` 属性值为 `false`

**输出字段**：
- `id`：widget 唯一标识
- `label`：中文标签
- `type`：类型（`connector` / `dynamicPanel` / `vectorShape` 等）
- `friendlyType`：类型中文名
- `x`, `y`, `width`, `height`：坐标和尺寸
- `opacity`：不透明度

### 5.6 粉红色连线识别

**筛选条件**：
- `type` 值为 `"connector"`（或 `friendlyType` 为 `"连接"`）
- `borderFill` 值为 `0xFFEC808D`

**输出字段**：
- 同 widget 基础属性
- `endPoint1`：端点 1 坐标
- `endPoint2`：端点 2 坐标
- `segmentPath`：连线路径

### 5.7 交互关系推断

**核心逻辑**：

```
对每条粉红色连线：
  1. 获取连线端点坐标 (x1, y1) 和 (x2, y2)
  2. 在 widget 列表中，找到坐标区域包含 (x1, y1) 的所有 widget → 起始端候选
  3. 在 widget 列表中，找到坐标区域包含 (x2, y2) 的所有 widget → 目标端候选
  4. 起始端候选按数组索引排序（索引越大越靠前）
  5. 最顶层（索引最大）的 widget 是"标记元素"（半透明矩形）
  6. 标记元素下一层（索引次大）的 widget 是"被覆盖的 UI 元素"
  7. 目标端候选指向的页面/弹窗是"跳转目标"
  8. 输出：被覆盖的 UI 元素 → 跳转目标
```

**坐标区域判断**：
- widget 区域 = `(x, y)` 到 `(x + width, y + height)`
- 连线端点 `(ex, ey)` 在区域内 = `x <= ex <= x + width && y <= ey <= y + height`

**边界情况**：
- 连线端点可能不在任何 widget 的精确区域内（连线端点可能在 widget 边缘外侧）
- 需要考虑容差范围（如 ±5px）
- 如果找不到匹配的 widget，标记为"无法定位"

---

## 6. 输出格式

### 6.1 扩展后的 JSON 结构

```json
{
  "page_name": {
    "texts": [...],           // 现有字段，不变
    "text_count": 123,        // 现有字段，不变
    "hidden_elements": [      // 新增：隐藏元素
      {
        "id": "uuid",
        "label": "中文标签",
        "type": "vectorShape",
        "friendlyType": "矩形",
        "visible": false,
        "opacity": 1.0,
        "x": 100, "y": 200,
        "width": 300, "height": 50
      }
    ],
    "connectors": [           // 新增：粉红色连线
      {
        "id": "uuid",
        "label": "连接",
        "type": "connector",
        "friendlyType": "连接",
        "borderFill": "0xFFEC808D",
        "endPoint1": {"x": 100, "y": 200},
        "endPoint2": {"x": 500, "y": 300}
      }
    ],
    "interactions": [         // 新增：推断的交互关系
      {
        "connector_id": "uuid",
        "trigger_widget": {   // 被覆盖的 UI 元素（实际被点击的）
          "id": "uuid",
          "label": "添加按钮",
          "x": 100, "y": 200,
          "width": 80, "height": 40
        },
        "overlay_widget": {   // 标记元素（覆盖在 trigger 之上的半透明矩形）
          "id": "uuid",
          "label": "标记-添加按钮",
          "x": 100, "y": 200,
          "width": 80, "height": 40,
          "opacity": 0.5
        },
        "target": {           // 跳转目标
          "type": "page",     // "page" | "panel" | "unknown"
          "label": "添加按钮弹窗",
          "page_name": "添加按钮弹窗.html"
        },
        "confidence": "high"  // "high" | "medium" | "low"
      }
    ]
  }
}
```

### 6.2 与现有输出的兼容性

- 现有 `texts` 和 `text_count` 字段完全不变
- 新增字段仅在启用 `--parse-data` 参数时输出
- 现有消费方忽略新字段即可继续使用

---

## 7. 实施建议

### 7.1 扩展方式

**推荐**：新增独立脚本 `scripts/parse_page_data.py`，不修改现有 `extract_axure.py` 的核心逻辑。

**理由**：
- 输入文件不同（`.html` vs `data.js`）
- 解析方式不同（HTMLParser vs 正则/递归下降）
- 输出字段独立
- 降低回归风险

### 7.2 入口整合

在 `extract_axure.py` 的 `main()` 中增加可选调用：

```
--parse-data   启用 data.js 解析（默认关闭）
```

或创建新的整合脚本 `scripts/parse_full.py` 同时调用两个解析器。

### 7.3 性能考量

| 页面 | data.js 大小 | widget 数量 | 预估解析时间 |
|------|-------------|------------|-------------|
| 设备列表 | 1.7 MB | 5,269 | ~3-5 秒 |
| 按钮组管理 | 778 KB | 3,060 | ~2-3 秒 |
| 按钮管理 | 778 KB | 2,951 | ~2-3 秒 |
| 常见问题 | — | 1,683 | ~1-2 秒 |
| 经典模式 | 335 KB | 1,259 | ~1 秒 |
| 其他页面 | < 300 KB | < 1,000 | < 1 秒 |

45 个页面总计预估 **1-2 分钟**。

### 7.4 依赖

所有解析仅需 Python 标准库（`re`, `json`, `os`），无需第三方包。

### 7.5 测试建议

1. 用按钮管理页面（widget 最多、结构最复杂）作为主要测试用例
2. 用经典模式页面（有粉红色连线）验证交互推断
3. 用用户管理页面（68 个隐藏元素）验证隐藏元素识别
4. 对比不同页面的变量名映射，确保值匹配策略正确
5. 用内容管理页面（15 个交互事件、20 条连线、3 条粉红色连线）验证交互解析

---

## 8. 边界情况与限制

| 场景 | 处理方式 |
|------|---------|
| 变量名冲突 | 通过值匹配避免，不依赖变量名 |
| 连线端点无匹配 widget | 标记为 `confidence: "low"`，输出端点坐标供人工判断 |
| 多个 widget 在同一坐标区域 | 按数组索引排序，取最顶层和次顶层 |
| 连线指向动态面板内的状态 | 需要解析 `dynamicPanel` 的 `diagrams` 子结构（暂未实现） |
| 连线跨页面 | 需要结合 `document.js` 的页面映射（暂未实现） |
| 标记元素不是半透明矩形 | 通过 `opacity < 1.0` 和 `friendlyType` 综合判断 |
| 连线本身不绑定交互事件 | 通过端点坐标定位附近 widget 的 interactionMap 关联 |
| 大文件解析（1.7MB） | parse_page_data.py 使用 token 级分割，避免完整 AST，~3-5 秒 |

---

> **版本**：2026-07-31 · 基于 `D:\0708123\docs\暮瑟` 47 个页面的实际数据验证 · 已实现于 `parse_page_data.py` + `analyze_connectors.py`