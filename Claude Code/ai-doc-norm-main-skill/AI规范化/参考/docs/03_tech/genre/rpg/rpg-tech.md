# RPG 技术规范

> 本文件是 RPG 类型的技术文档扩展，叠加在 `03_tech/common/tech-template.md` 之上。

---

## 一、RPG 核心系统模块

在通用模块基础上，RPG 必须包含以下专项模块：

| 模块名称 | 职责 | 优先级 |
|---------|------|-------|
| CombatModule | 战斗计算、技能释放、伤害结算 | P0 |
| CharacterModule | 角色属性、成长、装备管理 | P0 |
| QuestModule | 任务接取、追踪、完成判定 | P0 |
| DialogueModule | 对话流程、分支管理、触发条件 | P0 |
| WorldModule | 场景管理、NPC 管理、世界状态 | P1 |
| InventoryModule | 道具存储、装备穿戴、背包上限 | P1 |
| SkillTreeModule | 天赋解锁、点数管理、效果叠加 | P1 |

---

## 二、战斗系统数据结构

```
// 角色战斗属性
CharacterStats {
    maxHP:          int         // 最大生命值
    currentHP:      int         // 当前生命值
    attack:         int         // 基础攻击力
    defense:        int         // 基础防御力
    speed:          int         // 行动速度（影响回合顺序）
    critRate:       float       // 暴击率 0.0~1.0
    critDamage:     float       // 暴击伤害倍率，默认 1.5
    elementType:    ElementType // 元素属性（如有）
}

// 技能定义
Skill {
    skillId:        string
    name:           string
    type:           SkillType       // active / passive / ultimate
    costType:       ResourceType    // mp / rage / cooldown
    costValue:      int
    cooldown:       float           // 冷却时间（秒）
    targets:        TargetType      // single / aoe / self / ally
    effectList:     List<Effect>    // 效果列表
}

// 单次效果
Effect {
    effectType:     EffectType  // damage / heal / buff / debuff / summon
    valueType:      ValueType   // fixed / percent_attack / percent_maxhp
    value:          float
    duration:       float       // 持续时间（0 = 立即）
    chance:         float       // 触发概率 0.0~1.0
}

// 装备
Equipment {
    equipId:        string
    slot:           EquipSlot
    quality:        Quality         // normal / good / rare / epic / legend
    baseStats:      CharacterStats  // 基础属性加成
    affixes:        List<Affix>     // 词条列表
    specialEffect:  SpecialEffect   // 特殊效果（epic及以上）
}
```

---

## 三、战斗流程技术规范

### 3.1 伤害计算公式方向

```
最终伤害 = 基础伤害 × 暴击倍率 × 元素加成 × 防御减免

基础伤害  = 攻击力 × 技能倍率
防御减免  = 攻击力 / (攻击力 + 防御力)    // 建议使用此公式，防止防御溢出
暴击倍率  = 1.0（未暴击）或 critDamage（暴击）
元素加成  = 1.0（无克制）或 1.5（克制）或 0.75（被克制）
```

### 3.2 战斗状态机

```
CombatState 枚举：
IDLE        → 等待玩家操作
SELECTING   → 选择技能/目标
EXECUTING   → 执行技能动画
RESOLVING   → 伤害/效果结算
ENEMY_TURN  → 敌方行动（仅回合制）
WIN         → 战斗胜利
LOSE        → 战斗失败
```

**状态转换规则：**
- IDLE → SELECTING：玩家点击技能按钮
- SELECTING → EXECUTING：确认目标
- EXECUTING → RESOLVING：动画播放完成
- RESOLVING → IDLE / ENEMY_TURN：结算完成后判断
- 任意状态 → WIN/LOSE：满足胜负条件时强制切换

---

## 四、任务系统数据结构

```
// 任务定义
Quest {
    questId:        string
    type:           QuestType       // main / side / daily / weekly
    title:          string
    objectives:     List<Objective>
    prerequisites:  List<string>    // 前置任务 ID 列表
    rewards:        List<Reward>
    expireTime:     timestamp       // 0 = 永不过期
}

// 任务目标
Objective {
    objectiveId:    string
    type:           ObjectiveType   // kill / collect / visit / talk / craft
    targetId:       string          // 目标实体/道具 ID
    requiredCount:  int
    currentCount:   int
}
```

---

## 五、存档与进度管理

### 5.1 RPG 存档特殊要求

- **自动存档触发点：** 场景切换、关键剧情节点、玩家主动操作
- **存档版本兼容：** 存档结构变更时必须提供迁移脚本
- **多存档支持：** {{是（建议 3 个存档位）| 否（单存档）}} [必填]

### 5.2 关键存档字段

```
RPGSaveData extends PlayerSaveData {
    chapter:            int             // 当前主线章节
    completedQuests:    List<string>    // 已完成任务 ID
    activeQuests:       List<QuestProgress>
    worldFlags:         Map<string, bool>   // 世界状态标记（NPC死亡/事件触发等）
    characters:         List<CharacterSave> // 角色成长数据
    inventory:          InventorySave
    playTime:           int             // 累计游玩时间（秒）
}
```

---

## 六、RPG 性能特殊注意事项

| 场景 | 优化重点 |
|------|---------|
| 大型开放场景 | 对象池 + 视锥裁剪 + LOD 分级 |
| 大量战斗特效 | 粒子数量上限控制，优先级队列 |
| 对话/剧情场景 | 资源预加载，避免对话中卡帧 |
| 角色装备换装 | 使用材质替换而非重新实例化模型 |

---

## 待确认事项

- [ ] {{待确认内容}} — 负责人：{{姓名 | 待定}}
