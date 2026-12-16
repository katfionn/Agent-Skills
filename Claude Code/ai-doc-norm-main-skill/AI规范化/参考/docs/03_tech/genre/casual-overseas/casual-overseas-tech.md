# 海外休闲马甲包游戏技术规范

> 本文件是海外休闲马甲包类型的技术文档扩展，叠加在 `03_tech/common/tech-template.md` 之上。
> 与 `casual-tech.md` 的差异：去除 AdModule（无广告）；新增 MarqueeModule / FloatingTextModule / UILoginModule；HeartModule 标注为可选。

---

## 一、核心系统模块

在通用模块基础上，海外休闲马甲包类型的标准模块清单如下：

### P0 必须实现

| 模块名称 | 职责 | 备注 |
|---------|------|------|
| BoardModule | 棋盘/格子初始化、状态管理 | 依具体玩法选择是否需要 |
| LevelModule | 关卡加载、目标管理、胜负判定、结算数据 | |
| UILoginModule | 登录界面流程（纯客户端，无网络请求）| |
| SaveModule | 本地存档、关卡进度、货币持久化 | |
| UIModule | 界面管理、弹窗堆栈、转场 | 支持 7 个 P0 界面 |
| AudioModule | 音乐/音效播放、静音切换 | |
| ScoreModule | 分数计算、最高分记录、星级判定 | |

### P1 可选实现

| 模块名称 | 职责 | 启用条件 |
|---------|------|---------|
| MarqueeModule | 跑马灯文字队列管理、循环滚动动画 | 设计文档启用跑马灯 |
| FloatingTextModule | 全局飘字提示，队列控制 | 设计文档启用飘字 |
| BoosterModule | 道具使用、效果执行 | 设计文档有道具系统 |
| HeartModule | 生命值管理、恢复计时 | 设计文档启用生命系统 |

> **AdModule 不在本类型规范内**，该类型为纯单机无广告。

---

## 二、核心数据结构

### 2.1 关卡配置

```typescript
// 关卡配置（JSON 数据驱动，由策划配置）
interface LevelConfig {
    levelId:        string              // 如 "ep1_lv01"
    episode:        number              // 关卡包序号（1起）
    levelIndex:     number              // 包内关卡序号（1起）
    boardConfig:    BoardConfig         // 棋盘/玩法初始配置
    objectives:     LevelObjective[]    // 关卡目标列表
    moveLimit:      number              // 步数上限（0=无限/时间模式）
    timeLimit:      number              // 时间上限秒（0=步数模式）
    starThresholds: [number, number, number]  // 1/2/3星分数阈值（未启用星级时全填0）
}

// 关卡目标
interface LevelObjective {
    type:           string          // "score" | "collect" | "clear_obstacle" | 其他
    targetId?:      string          // 目标元素 ID（collect/clear 时有效）
    requiredCount:  number
}
```

### 2.2 存档数据

```typescript
// 全量本地存档
interface PlayerSaveData {
    version:        number                          // 存档版本号
    hasLoggedIn:    boolean                         // 是否已完成登录界面（控制是否再显示）
    levelProgress:  Record<string, LevelProgress>   // key=levelId
    settings:       PlayerSettings
    currency?:      Record<string, number>          // 软货币（有经济系统时）
}

interface LevelProgress {
    status:     'locked' | 'unlocked' | 'completed'
    stars:      number                              // 0=未评级 / 1~3星
    bestScore:  number
    completedAt: number | null                      // timestamp ms
}

interface PlayerSettings {
    bgmEnabled:     boolean
    sfxEnabled:     boolean
    vibrationEnabled: boolean
}
```

### 2.3 结算数据

```typescript
// 关卡结算传入 PopupResult 的数据
interface LevelResultData {
    levelId:        string
    isWin:          boolean
    score:          number
    bestScore:      number
    stars:          number                  // 0=未启用星级 / 1~3
    failReason?:    'no_moves' | 'timeout'  // 失败时有值
    movesUsed:      number
}
```

---

## 三、UILoginModule 技术规范

**职责：** 管理登录界面的显示逻辑，判断是否需要展示，记录已登录状态。无网络请求，无真实鉴权。

```typescript
interface UILoginModule {
    // 判断是否需要显示登录界面
    // 逻辑：SaveData.hasLoggedIn === false 时显示
    shouldShowLogin(): boolean

    // 记录已完成登录（点击"进入游戏"或"跳过"时调用）
    markLoginDone(): void

    // 重置登录状态（设置界面"退出账号"时调用）
    resetLogin(): void
}
```

**界面流程：**
```
游戏启动
  → 读取 SaveData.hasLoggedIn
  → false → 显示 UILogin
      → 玩家点击"进入游戏" / "跳过" → markLoginDone() → 跳转 UILevelMap
  → true  → 跳过 UILogin，直接进入 UILevelMap
```

---

## 四、ScoreModule 技术规范

**职责：** 关卡内分数实时计算；关卡结束后判定星级；更新 bestScore 存档。

```typescript
interface ScoreModule {
    // 关卡开始时初始化
    init(config: LevelConfig): void

    // 操作触发加分（由 BoardModule / GameplayModule 调用）
    addScore(amount: number, multiplier?: number): void

    // 获取当前分数
    getCurrentScore(): number

    // 计算星级（返回 0~3，0=未启用）
    calcStars(score: number, thresholds: [number,number,number]): number

    // 生成结算数据
    buildResultData(levelId: string, isWin: boolean, failReason?: string): LevelResultData
}
```

---

## 五、MarqueeModule 技术规范

**职责：** 加载跑马灯消息配置，驱动 CompMarquee 组件水平循环滚动。

```typescript
// 跑马灯消息配置（本地 JSON）
// 文件路径：resources/data/marquee-config.json
interface MarqueeConfig {
    messages: Array<{
        text:   string
        type:   'normal' | 'alert'     // normal=白字，alert=强调色
    }>
}

interface MarqueeModule {
    // 启动时加载配置
    load(): Promise<void>

    // 获取消息列表（供 CompMarquee 组件使用）
    getMessages(): MarqueeConfig['messages']
}
```

**滚动逻辑：**
```
CompMarquee 节点挂载 MarqueeComponent 脚本
  → onEnable 时启动滚动动画
  → 消息文字节点从右边界（x = 容器宽/2）开始
  → 以 speed px/s 向左匀速移动
  → 当文字左边界超出容器左边界时，重置到右边界（无缝循环）
  → 多条消息：前一条结束后接第二条，间距 120px
  → 所有消息播完后从第一条重新开始
```

**性能约束：** 使用 Tween 或 `update()` 驱动，不使用 `cc.repeatForever` 套嵌过多层动画节点。

---

## 六、FloatingTextModule 技术规范

**职责：** 全局单例，接收飘字请求，从对象池取出节点，播放飘动动画后回收。

```typescript
interface FloatingTextModule {
    // 显示飘字（全局调用）
    // worldPos: 触发位置（世界坐标），不传则屏幕中央
    show(text: string, style: 'normal' | 'reward' | 'warn', worldPos?: Vec2): void
}
```

**实现要点：**
```
对象池：预创建 6 个飘字节点，避免频繁创建销毁
队列：同时最多 3 条显示，超出时排队等待（不丢弃）
动画：
  - duration: 1.2s
  - 位移：起始 worldPos，向上 +80px（世界空间）
  - 透明度：前 70% 时间保持 1，后 30% 时间线性降至 0
  - 使用 UILayer 层最高 zIndex 节点挂载，保证在所有 UI 之上

节点挂载位置：Canvas/UIFloatingTextLayer（zIndex 最高，常驻）
```

---

## 七、界面导航流程

```
冷启动
  → UILoading（加载资源）
  → 检查 hasLoggedIn
      → false → UILogin → 点击进入 → UILevelMap
      → true  → UILevelMap
  → UILevelMap（点击关卡）
  → UIGameplay（游戏关卡，含 UITutorial 覆盖层）
      → 结算 → PopupResult
          → 点击"下一关" → UIGameplay（下一关）
          → 点击"返回选关" → UILevelMap
      → 点击设置 → PopupSettings（弹窗）
      → 点击返回 → PopupConfirm（可选，二次确认）→ UILevelMap
```

**界面 zIndex 分层：**

| 层级 | 界面 | zIndex |
|------|------|--------|
| 基础场景层 | UILogin / UILevelMap / UIGameplay | 0 |
| 弹窗层 | PopupResult / PopupSettings / PopupAlert | 100 |
| 二级弹窗层 | PopupConfirm | 150 |
| 系统覆盖层 | UILoading / UITutorial | 200 |
| 飘字层 | UIFloatingTextLayer | 300 |

---

## 八、本地存储方案

| 数据类型 | 存储方式 | 加密 | 说明 |
|---------|---------|------|------|
| 全量存档（关卡进度、登录状态、货币）| localStorage（H5）/ 文件系统（原生）| 否 | JSON，启动时全量读入内存 |
| 用户设置 | 合并在存档中 | 否 | |
| 跑马灯配置 | 本地 resources/data/marquee-config.json | 否 | 启动时读取，不存档 |

**无云端存储：** 纯单机，无跨设备同步需求。

---

## 九、性能预算

| 指标 | 目标值 | 上限值 |
|------|-------|-------|
| 启动至登录界面 | ≤ 2s | ≤ 3s |
| 关卡加载时间 | ≤ 0.5s | ≤ 1s |
| 内存占用（运行时）| ≤ 150 MB | ≤ 200 MB |
| 包体大小（初始安装包）| ≤ 60 MB | ≤ 80 MB |
| 帧率（游戏中）| 60 fps | ≥ 30 fps |
| Draw Call（游戏界面）| ≤ 15 | ≤ 25 |

---

## 十、数据分析埋点（最小集，P2）

| 事件名称 | 触发时机 | 必传参数 |
|---------|---------|--------|
| `login_skip` | 点击登录界面"跳过"按钮 | — |
| `login_complete` | 点击登录界面"进入游戏" | — |
| `level_start` | 进入关卡 | levelId, attempt_count |
| `level_complete` | 通关 | levelId, score, stars, moves_used |
| `level_fail` | 失败 | levelId, fail_reason, score, moves_used |
| `booster_use` | 使用道具（有道具系统时）| levelId, booster_type |

> 埋点为可选（P2），首版可不接入，后续接轻量分析 SDK（如 Firebase Analytics）。

---

## 待确认事项

- [ ] Cocos Creator 版本号确认（3.7 / 3.8）— 负责人：待定
- [ ] 是否启用生命系统（HeartModule），影响模块优先级 — 负责人：待定
- [ ] 关卡配置文件组织方式：单文件 all-levels.json vs 按关卡包分文件 — 负责人：待定
- [ ] MarqueeModule 文案内容维护方式（纯本地 JSON vs 后续考虑远程配置）— 负责人：待定
