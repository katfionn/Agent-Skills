---
name: skill-installer
description: 在本 Rakazo 团队空间为当前组织安装并注册任意外部 Skill。涵盖文件部署到 shared/、skill_create 注册、兼容性核查、凭据管理、外部服务确认三条规则。触发词：安装skill、安装技能、install skill、/skill-installer。
version: "1.0.0"
author: rakazo专家
---

# skill-installer — 团队 Skill 安装规范

本 Skill 是本空间的 Skill 安装操作手册，同时记录了已安装 Skill（distilly、huashu-nuwa/nuwa-skill、a-share-research-toolkit、a-stock-quote、rakazo-browser-workflow、last30days）的安装路径与注册方式，供日后维护和复用。

---

## 一、空间文件布局

```
/home/rakazo/
  shared/
    skills/                          ← 通用多 Bot 可用的 Skill 目录
      <skill-name>/
        SKILL.md                     ← 完整上游 SKILL.md（原样保留）
        references/
        scripts/
        ...
      skill-installer/               ← 本 Skill 自身
    investment-expert-skills/        ← 投资专家 bot 专属 Skill 目录
      a-share-research-toolkit/
      a-stock-quote/
  bots/
    <bot-id>/
      skills/                        ← 仅该 bot 私有的 Skill（极少用）
```

注册数据库中的 Skill body 是一个**轻量包装**：触发时指引 Bot 用 `read_file` 加载完整 SKILL.md，而不是把整个文件塞进 skill_create。这样可以保留完整脚本目录、按需渐进加载，也不会超出 skill_create 的 body 大小限制。

---

## 二、安装流程（Step by Step）

### Step 1：获取来源

```bash
# GitHub 仓库（最常见）
git clone --depth 1 --filter=blob:none <repo-url> /tmp/<tmpname>
# 确认 Skill 目录结构
find /tmp/<tmpname>/<skill-subdir> -maxdepth 3 -type f -printf '%P\n' | sort
```

如果来源是 URL 直链或 ZIP，改用 curl/unzip，原则不变。

### Step 2：三条前置规则（先核查，再动手）

**规则 A — 兼容性**
- 读取 SKILL.md frontmatter 的 `compatibility` 字段，检查 `requires.bins`、`requires.env`、`scripts/` 中的 import、`requirements.txt` / `package.json`，与当前 Bot 电脑环境对比。
- 在本空间 Bot 电脑上运行：`python3 --version; node --version; uv --version`，核对是否满足。
- **先把所有可行方案和能力探索清楚**（包括 uv run --with、conda 环境、降级依赖等），再和用户确认；不要一发现问题就抛给用户让其自行解决。

**规则 B — 凭据/授权**
- 检查 SKILL.md `optionalEnv`/`requires.env`，列出哪些 key 是必须的、哪些是可选的，各自对应什么功能。
- 询问用户是否要填写，如需要则用 `request_secret(auth={type:"command"}, name="<KEY_NAME>")` 存入保管库；从不把凭据贴在聊天或文件里。

**规则 C — 外部服务**
- 若 Skill 依赖第三方 API（需付费/申请）或需自行部署服务（如 MCP server、代理、Chrome 实例），需明确：
  1. 服务是什么、如何注册/部署；
  2. 至少给出可在本服务器（1Panel/Docker Compose）落地的一个具体方案；
  3. 和用户确认方案后再继续，不要跳过这步默默安装后让用户发现依赖未满足。

### Step 3：部署文件

```bash
SRC=/tmp/<tmpname>/<skill-subdir>
DST=/home/rakazo/shared/skills/<registered-name>    # 通用 Skill 用 shared/skills/
# DST=/home/rakazo/shared/investment-expert-skills/<name>  # 投资 bot 专属时用

cp -a "$SRC" "$DST"

# 写安装元数据（便于日后核查来源和版本）
cat > "$DST/INSTALL-INFO.txt" <<'EOF'
Installed from: <repo-url>
Upstream commit: <commit-sha>
Skill version: <version>
Install scope: shared Team Computer — shared/skills/<name>/
Runtime: scripts only run on user request; never auto-executed.
EOF

# 验证
printf 'file count: '; find "$DST" -type f | wc -l
printf 'size: '; du -sh "$DST" | cut -f1
sha256sum "$DST/SKILL.md"
```

### Step 4：注册（skill_create）

从上游 SKILL.md 读取 name 和 description，然后用轻量包装 body 注册：

```
skill_create(
  name        = "<registered-name>",
  description = "<从上游 SKILL.md frontmatter 取>",
  body        = """
---
name: <registered-name>
description: <description>
version: <version>
---

# <skill-name> — installed engine entrypoint

完整文件已安装于 `shared/skills/<registered-name>/`，脚本在用户触发时才执行，安装期间不运行。

## On trigger
1. 用 read_file 读取 `shared/skills/<registered-name>/SKILL.md` 全文（若截断则按 offset 续读），以其为规范操作指引。
2. 所有 references/ 和 scripts/ 路径均从 `shared/skills/<registered-name>/` 解析。
3. Shell 执行时工作目录为本 bot home，共享目录路径为 `../../shared/skills/<registered-name>`（相对 bot home 的写法：从 /home/rakazo/bots/<bot-id>/ 走 ../../shared/skills/<name>）。
4. 严格遵守上游 SKILL.md 的授权、引用、隐私和执行规则。

来源：<repo-url>（<license>；上游版本 <version>）。
  """
)
```

### Step 5：验证

```
skill_read("<registered-name>")   # 确认注册成功，description 与上游一致
# 若有 Python 脚本：
python3 shared/scripts/main.py --help   # 或 dry-run，确认依赖可用（用 uv run --with 安装缺失依赖）
```

---

## 三、已安装 Skill 清单

| 注册名 | 文件位置 | 来源 | 安装时间 |
|---|---|---|---|
| `distilly` | `shared/skills/distilly/` | https://github.com/elie222/distilly | 2026-12-05 |
| `huashu-nuwa` | `shared/skills/nuwa-skill/` | https://github.com/alchaincyf/nuwa-skill | 2026-12-05 |
| `a-share-research-toolkit` | `shared/investment-expert-skills/a-share-research-toolkit/` | 内部 | 2026-12-05 |
| `a-stock-quote` | `shared/investment-expert-skills/a-stock-quote/` | 内部 | 2026-12-05 |
| `rakazo-browser-workflow` | `shared/skills/rakazo-browser-workflow/` | 内部编写 | 2026-12-08 |
| `last30days` | `shared/skills/last30days/` | https://github.com/mvanhorn/last30days-skill | 2026-12-13 |
| `skill-installer` | `shared/skills/skill-installer/` | 内部编写 | 2026-12-13 |
| `self-improving-agent` | `shared/skills/self-improving-agent/` | 用户提供的本地文件（Rakazo 适配版） | 2026-12-13 |

---

## 四、更新已安装 Skill

```bash
# 拉上游最新
git -C /tmp/<tmpname> fetch --depth 1 origin main && git -C /tmp/<tmpname> reset --hard origin/main
# 覆盖共享目录（保留 INSTALL-INFO.txt）
cp -a /tmp/<tmpname>/<skill-subdir>/. /home/rakazo/shared/skills/<name>/
# 更新注册（如 description 或 body 有变化）
skill_update(name="<name>", ...)
```

---

## 五、卸载

```bash
rm -rf /home/rakazo/shared/skills/<name>
# 然后调用 skill_delete("<name>")
```
