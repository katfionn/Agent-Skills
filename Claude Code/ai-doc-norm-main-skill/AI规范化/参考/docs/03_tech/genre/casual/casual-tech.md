# 休闲游戏技术规范

> 本文件是休闲游戏类型的技术文档扩展，叠加在 `03_tech/common/tech-template.md` 之上。

---

## 一、休闲游戏核心系统模块

在通用模块基础上，休闲游戏必须包含以下专项模块：

| 模块名称 | 职责 | 优先级 |
|---------|------|-------|
| BoardModule | 棋盘/格子初始化、状态管理 | P0 |
| MatchModule | 消除/匹配逻辑判定 | P0 |
| LevelModule | 关卡加载、目标管理、胜负判定 | P0 |
| BoosterModule | 道具使用、效果执行 | P0 |
| HeartModule | 生命值管理、恢复计时 | P1 |
| AdModule | 激励视频广告集成与触发管理 | P1 |
| AnalyticsModule | 关卡漏斗、付费事件上报 | P1 |

---

## 二、棋盘系统数据结构

```
// 棋盘定义
Board {
    width:          int
    height:         int
    cells:          Array2D<Cell>       // 二维格子数组
    obstacles:      List<Obstacle>      // 障碍物列表
    specialCells:   List<SpecialCell>   // 特殊格子（传送、锁定等）
}

// 格子
Cell {
    row:            int
    col:            int
    piece:          Piece               // 当前格子的棋子（null = 空）
    obstacle:       Obstacle            // 覆盖该格子的障碍（null = 无）
    cellType:       CellType            // normal / locked / empty / portal
}

// 棋子
Piece {
    pieceId:        string
    colorType:      ColorType           // 颜色/类型枚举
    pieceType:      PieceType           // normal / special / booster
    matchGroup:     int                 // 0 = 未分组，>0 = 已识别的消除组
}

// 障碍物
Obstacle {
    obstacleId:     string
    type:           ObstacleType        // 障碍类型枚举（对应设计文档）
    hp:             int                 // 需要击中次数
    position:       CellPosition
}
```

---

## 三、消除逻辑规范

### 3.1 匹配判定流程

```
玩家操作（交换/点击）
  → 合法性检查（是否产生消除）
  → 若不合法：回滚动画，不消耗步数
  → 若合法：
      1. 标记消除组
      2. 播放消除动画
      3. 触发特效与音效
      4. 更新棋盘状态（移除棋子、障碍减血）
      5. 棋子下落填充
      6. 检查连锁消除
      7. 更新分数与目标进度
      8. 检查胜负条件
```

### 3.2 特殊棋子生成规则

| 消除数量 | 生成的特殊棋子 | 说明 |
|---------|-------------|------|
| 4 个直线 | {{道具名，如：炸弹}} | {{描述效果}} |
| 5 个直线 | {{道具名，如：彩虹球}} | {{描述效果}} |
| L/T 形（5个）| {{道具名}} | {{描述效果}} |

---

## 四、关卡数据结构

```
// 关卡配置（数据驱动，由策划配置）
LevelConfig {
    levelId:        string
    episode:        int
    targetType:     List<LevelTarget>   // 关卡目标列表
    moveLimit:      int                 // 步数上限（0 = 时间模式）
    timeLimit:      int                 // 时间上限秒（0 = 步数模式）
    boardConfig:    BoardConfig         // 棋盘初始配置
    obstacleList:   List<ObstacleConfig>
    boosterAllowed: List<BoosterType>   // 本关允许使用的道具
    starThresholds: [int, int, int]     // 1/2/3 星的分数阈值
}

// 关卡目标
LevelTarget {
    type:           TargetType      // score / collect / clear_obstacle / reach_bottom
    targetId:       string          // 目标道具/障碍 ID（type 为 collect/clear 时有效）
    requiredCount:  int
}
```

---

## 五、生命值系统技术规范

```
// 生命值状态
HeartState {
    currentHearts:  int
    maxHearts:      int             // 通常为 5
    lastHeartTime:  timestamp       // 上次恢复时间戳
    recoverInterval: int            // 恢复间隔（秒），通常 1800s = 30min
}
```

**恢复计算逻辑：**

```
离线恢复计算（每次启动/前台时执行）：
elapsedSeconds = now - lastHeartTime
recoveredCount = floor(elapsedSeconds / recoverInterval)
newHearts = min(currentHearts + recoveredCount, maxHearts)
若 newHearts == maxHearts，lastHeartTime 重置为 null（满血不计时）
```

---

## 六、广告集成规范

**广告类型与触发点：**

| 广告类型 | 触发场景 | 奖励 | 频率限制 |
|---------|---------|------|--------|
| 激励视频（RV）| 失败后继续、道具获取、加速恢复 | 对应奖励 | 每关卡最多 {{N}} 次 |
| 插屏（Interstitial）| 关卡失败后、长时间游戏间隔 | 无 | 每 {{N}} 分钟最多 1 次 |
| Banner | 主界面、关卡选择界面 | 无 | 持续展示 |

**广告 SDK 集成要求：**
- 激励视频必须在广告播放完整后才触发奖励（不可跳过）
- 广告加载失败时，按钮不显示（不显示无法使用的按钮）
- 广告展示前检查网络状态，无网络时给出提示

---

## 七、数据分析埋点规范

> 🤖 提示：以下是休闲游戏必须埋点的关键事件，缺少这些数据无法进行关卡难度优化。

| 事件名称 | 触发时机 | 必传参数 |
|---------|---------|--------|
| `level_start` | 进入关卡 | levelId, attempt_count |
| `level_complete` | 通关 | levelId, moves_used, score, stars, time_used |
| `level_fail` | 失败 | levelId, fail_reason, moves_used |
| `booster_use` | 使用道具 | levelId, booster_type, is_paid |
| `heart_purchase` | 付费恢复生命 | purchase_type（ad/currency）|
| `ad_show` | 展示广告 | ad_type, placement |
| `ad_reward` | 激励广告完成 | ad_type, reward_type |

---

## 待确认事项

- [ ] {{待确认内容}} — 负责人：{{姓名 | 待定}}
