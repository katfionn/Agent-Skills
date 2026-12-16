# Axure导出文件结构详解

## 目录结构

Axure RP导出HTML原型后的典型目录结构：

```
prototype-export/
├── index.html              ← 主入口（带侧边栏导航）
├── start.html              ← 简洁入口
├── start_with_pages.html   ← 带页面列表的入口
├── 用户管理.html            ← 业务页面（根目录）
├── 消息记录.html            ← 业务页面
├── 组织架构.html            ← 业务页面
├── data/
│   ├── document.js         ← 站点地图（页面层级+变量定义）
│   └── styles.css          ← 全局样式
├── resources/
│   ├── scripts/            ← Axure运行时JS
│   └── images/             ← 框架图标
├── files/                  ← 页面数据文件
├── images/                 ← 原型图片资源
└── css/                    ← 页面样式
```

## 关键文件说明

### document.js（站点地图）

这是最重要的元数据文件，包含：
- 所有页面的名称和URL映射
- 页面层级关系（父子嵌套）
- 以压缩JS变量赋值形式存储

**结构特征**：
- 通常只有5-6行
- 第5行（index 4）是最长的一行，包含所有变量定义
- 变量名是短标识符（如 `cI`, `cL`, `s`, `u`）
- 字符串变量格式：`VAR="value"`
- 页面条目格式：`_(s,ID_VAR,u,NAME_VAR,w,x,y,URL_VAR)`
- 子节点标记：`,A,[children...]`
- 可能带UTF-8 BOM，需用 `utf-8-sig` 编码读取

### 业务HTML页面

每个业务页面对应一个 `.html` 文件，文本内容嵌入在HTML中：
- 所有内容包裹在 `id="base"` 的div内
- 每个widget的可见文本在 `id="<widget_id>_text"` 的div中
- 文本用 `<span>` 标签包裹
- 同一个文本可能在多个widget中重复出现

### 需要跳过的文件

| 文件/目录 | 原因 |
|-----------|------|
| `index.html` | Axure入口页，无业务内容 |
| `start.html` | Axure入口页 |
| `start_with_pages.html` | Axure入口页 |
| `_blank.html` | 空白模板页 |
| `resources/` | Axure运行时JS/CSS |
| `data/` | 元数据和样式 |
| `files/` | 页面数据文件（非HTML） |
| `plugins/` | 插件文件 |
| `images/` | 图片资源 |

## 文本提取原理

### 方法1：精确提取（推荐）

定位 `id="base"` → 找 `_text` 后缀div → 提取内部 `<span>` 文本。
优点：准确过滤框架噪声。缺点：需要HTML解析器。

### 方法2：正则提取（快速预览）

用 `>([^<]{2,})<` 正则匹配所有标签间文本。
优点：简单快速。缺点：会混入部分框架文本，需后处理过滤。

### 方法3：纯文本转换

去除 `<script>`/`<style>` 后替换所有标签为换行。
优点：最简单。缺点：丢失结构信息，噪声最多。

## 常见Axure版本差异

- **Axure 8**: 页面文件在根目录，document.js在data/下
- **Axure 9**: 结构与8类似，但变量命名可能不同
- **Axure 10**: 可能使用不同的压缩格式，需验证正则模式

本技能的脚本基于Axure 9/10导出格式开发，如遇其他版本需调整正则。
