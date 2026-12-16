# Agent-Skills

个人在多个 AI Agent 环境下针对具体工程场景与实际痛点沉淀、打磨出的技能（Skills）集合，涵盖**文档规范化流转、原型解析、服务器运维及团队技能治理**等方向。

---

## 实践与沉淀总结

在持续编写和迭代 Agent Skills 的过程中，仓库内的技能逐渐形成了几条核心设计原则：

1. **职责分层，避免单点上下文过载**
   复杂工作流不应把所有规则塞进单个 Prompt。以 `ai-doc-norm-main-skill` 为例，结构从最初的单体演化为「主 Skill 统一入口与路由分发 + 职能子 Skill 独立执行与质检」，主入口只管上下文检索、岗位识别与任务编排，大幅降低了规则冲突和长上下文遗忘。
2. **确定性能力交给代码，风险操作分级兜底**
   能用脚本确定性提取或校验的内容（如原型文件解析、API 鉴权与请求构造），优先用 Python 脚本实现而非依赖模型概率性猜测；涉及线上变更的操作则通过三层权限（`L0 / L1 / L2`）与读写入口分离进行硬隔离，确保可自动放行与人工审批边界清晰。
3. **按需渐进加载，兼容不同运行时能力**
   通过 `SKILL.md` 轻量入口配合 `references/` 分域索引（如将 614 个接口按 9 大领域拆分，或通过轻量包装指引按需读取全文），减少无关 Token 消耗；面对能力差异（如 Agent 是否具备视觉识别能力），提供自动降级路径（截图 → SVG → Mermaid 文本），保证技能在任何环境下都能稳定闭环。
4. **通用能力与平台定制分离**
   与具体客户端强绑定的工作流放在对应目录（如 `Claude Code/`、`Rakazo/`），可跨 Claude Code、Codex、Cursor、Manus、Rakazo 等多种标准运行时复用的技能统一沉淀在 `General/` 下。

---

## 目录结构

目录树展示至各**主技能根目录**（以包含 `SKILL.md` 作为主技能识别标准，不展开技能内部子目录及附属文件）：

```text
Agent-Skills/
├── Claude Code/
│   ├── ai-doc-norm-main-skill/     # AI 规范化主 Skill（统一入口 + 职能分发器）
│   └── axure-html-parser/          # Axure HTML 原型解析器
├── General/
│   └── 1panel-api/                 # 1Panel v2 多服务器运维管理 Skill
├── Rakazo/
│   └── skill-installer/            # Rakazo 团队空间 Skill 安装与注册规范
├── LICENSE                         # Mozilla Public License 2.0
└── README.md
