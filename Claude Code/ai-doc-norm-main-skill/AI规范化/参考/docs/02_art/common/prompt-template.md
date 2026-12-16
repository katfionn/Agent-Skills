# AI 出图 Prompt 规范

> 本文件定义 AI 出图 Prompt 的标准结构和写法规则。
> AI 生成 `asset-list.md` 时，每条资源的 Prompt 必须遵守本规范。
> 兼容 Midjourney v6+ / Stable Diffusion（SD WebUI / ComfyUI）/ DALL·E 3。

---

## 一、Prompt 通用结构

每条资源的 Prompt 按以下固定顺序组织，段落之间用逗号分隔：

```
[画面主体] [细节描述] [风格词组] [技术参数] [构图与视角]
Negative: [负向词组]
```

---

## 二、各段落写法规范

### 段落一：画面主体（必填）

描述图片的核心内容，用名词短语，不用句子。

| 资源类型 | 写法示例 |
|---------|---------|
| 角色立绘 | `a female warrior in armor, full body` |
| 怪物 | `a fire dragon monster, front view` |
| 场景背景 | `fantasy forest background, horizontal, no characters` |
| UI 按钮 | `golden button UI element, transparent background` |
| 图标 | `sword icon, square format, transparent background` |
| 特效帧 | `fire explosion effect frame, single frame, transparent background` |

---

### 段落二：细节描述（必填）

补充颜色、材质、氛围等关键细节。直接从美术风格指南的色调规范和视觉特征提取。

示例：
```
deep blue and gold color scheme, metal texture, glowing runes, epic fantasy atmosphere
```

---

### 段落三：风格词组（必填）

从 `style-matching.md` 对应风格的"风格关键词"字段提取，直接使用。

| 游戏风格 | 风格词组示例 |
|---------|------------|
| 写实卡通 | `anime style, cel shading, high detail, game art, 2D illustration` |
| 卡通 | `cartoon style, vibrant colors, cute, flat shading, mobile game art` |
| 像素 | `pixel art, 16-bit, limited color palette, retro game art` |
| 水墨 | `ink wash painting style, Chinese traditional art, brush strokes` |
| 暗黑写实 | `dark fantasy, realistic, gritty, detailed texture, cinematic lighting` |
| 赛博朋克 | `cyberpunk, neon lights, futuristic, sci-fi, dark background` |

---

### 段落四：技术参数（必填）

控制输出质量和格式的关键词：

```
high quality, sharp focus, clean edges, game asset, professional illustration
```

**透明背景资源（角色/图标/UI元素/特效）必须加：**
```
transparent background, isolated, no background
```

**场景背景资源必须加：**
```
no text, no UI elements, no characters, wide shot
```

---

### 段落五：构图与视角（必填）

| 资源类型 | 构图描述 |
|---------|---------|
| 角色全身立绘 | `full body, standing pose, front view, centered` |
| 角色半身立绘（对话用）| `upper body, portrait, slight angle` |
| BOSS | `full body, intimidating pose, slight low angle` |
| 横版场景背景 | `landscape, horizontal composition, 16:9 ratio, layered depth` |
| 竖版场景背景 | `portrait orientation, 9:16 ratio, vertical composition` |
| 图标 | `centered, square composition, 1:1 ratio` |
| UI 按钮 | `horizontal, centered, rectangular` |

---

### 负向词组（必填）

所有资源通用负向词：
```
blurry, low quality, watermark, signature, text, letters, cropped, out of frame, deformed, extra limbs, ugly, bad anatomy
```

**角色/怪物额外加：**
```
extra fingers, missing limbs, distorted face, bad proportions
```

**背景资源额外加：**
```
characters, people, UI elements, interface, buttons
```

**透明背景资源额外加：**
```
white background, colored background, gradient background, shadow outside object
```

---

## 三、完整 Prompt 示例

### 示例 A：RPG 写实卡通风格 — 女战士全身立绘

```
a female warrior in full armor, long silver hair, glowing blue eyes, full body, standing pose, front view, centered,
deep blue and silver color scheme, ornate metal armor, magical runes, epic fantasy atmosphere,
anime style, cel shading, high detail, game art, 2D illustration,
high quality, sharp focus, clean edges, game asset, transparent background, isolated,
full body, standing pose, front view, centered

Negative: blurry, low quality, watermark, text, cropped, extra fingers, missing limbs, distorted face, white background, colored background, shadow outside object
```

---

### 示例 B：休闲卡通风格 — 游戏棋盘背景（森林主题）

```
cute cartoon forest background, mushrooms and flowers, bright green trees, soft sunlight,
vibrant pastel colors, cheerful and playful atmosphere,
cartoon style, flat shading, mobile game art, cute, colorful,
high quality, no text, no UI elements, no characters, wide shot,
landscape, horizontal composition, 16:9 ratio

Negative: blurry, low quality, watermark, characters, people, UI buttons, text, dark colors, realistic
```

---

### 示例 C：RPG 写实卡通风格 — 技能图标（火焰魔法）

```
fire magic spell icon, flame swirl, glowing orange and red,
warm color scheme, magical energy, fantasy game icon,
anime style, cel shading, game art,
high quality, sharp focus, transparent background, isolated, square composition,
centered, 1:1 ratio, icon design

Negative: blurry, watermark, text, white background, colored background, extra elements, complex background
```

---

## 四、各工具参数补充

### Midjourney 追加参数

在 Prompt 末尾加：
```
--ar 1:1        图标/UI按钮
--ar 9:16       竖版角色立绘/竖版背景
--ar 16:9       横版场景背景
--ar 3:4        半身立绘/弹窗背景
--v 6 --style raw --q 2
```

### Stable Diffusion / ComfyUI 推荐设置

| 参数 | 推荐值 |
|------|-------|
| Sampling Method | DPM++ 2M Karras |
| Sampling Steps | 25~35 |
| CFG Scale | 7~9 |
| 分辨率 | 按资源规格设定，建议为 8 的倍数 |
| 透明背景 | 使用 LayerDiffusion 或 RMBG 后处理 |

---

## 五、批量出图命名规则

按以下顺序命名输出文件，与 `asset-list.md` 的资源名称一一对应：

```
[asset-list 中的资源名称]_v[版本号].png
示例：char_hero_portrait_v1.png
```

修改后递增版本号：`_v2.png`、`_v3.png`，保留历史版本直到确认为止。
