# Understand Book Hub (`understand-book-hub`)

> **EPUB 是给视网膜排版的，`.ubk` 是给上下文窗口排推理骨架的。**  
> *EPUB is laid out for retinas; `.ubk` is laid out for context windows.*

**[🌐 在线交互公式透镜浏览器（495 篇科学空间大模型专题）](https://adaelon.github.io/understand-book-hub/)** · **[📦 下载离线 `.ubk` 单文件书包](../../releases)** · **[🖥️ Understand Book 桌面阅读器（支持双击打开 `.ubk` 与秒出数学演示页）](https://github.com/adaelon/understand-book/releases/latest)**

`understand-book-hub` 是 [Understand Book](https://github.com/adaelon/understand-book) 的公开预构建书包中心、**`.ubk` 在线流式透镜（Cloud Lens）静态站**与配套 Coding Agent 技能库。每一本书都被预编译为单一的 **`.ubk`（Understand Book Package，`ubk.v1`）** 文件——底层是一个零外部依赖的标准 **SQLite 3 单文件数据库**（`application_id = 0x55424B31` `"UBK1"`）。

---

## 🔥 首发专题：苏剑林「科学空间」大模型与数学推导透镜（495 篇 · 100% 对齐 [`spaces-index`](https://github.com/caojiaolong/spaces-index)）

读苏剑林老师的文章时，核心推导往往跨十几篇连续演进（如 `RoPE → NTK / ReRoPE → 底数选择`，或 `Adam → Tiger / Lion → Muon`）。单篇复制粘贴问 AI 时，AI 常缺少前序文章的记号约定与跨篇关联。

我们在致敬并完全兼容 [`caojiaolong/spaces-index`](https://github.com/caojiaolong/spaces-index) 逐字节校验原文镜像的基础上，将 **495 篇 AI、大模型、扩散模型与优化器核心文章** 的预构建推理层导出为**零后端静态流式透镜（`spaces-lens/`）**与**单文件 `.ubk` 书包**：

- **11,615 条结构化公式语义**：覆盖每个符号的定义、量纲/定义域与上下文作用；
- **10 大板块 + 8 条跨篇演进主线 + 1,995 个关键推导停靠点**；
- **495 / 495 篇 `post_id` 与 `spaces-index` 1:1 精确对齐**，且**严格物理分离“苏剑林原文”与“Understand Book 系统导读层”**（不改写原文一字，不冒充作者表述）。

### 方式一：零安装 · 零下载大文件（Codex / Claude Code / Cursor 30 秒直连）

无需安装任何二进制 MCP、无需下载 239 MB 大文件！只需一行命令挂载纯文本 [`skills/spaces-lens/SKILL.md`](skills/spaces-lens/SKILL.md)：

```bash
# Codex / Antigravity / 通用 .agents 目录
curl -fsSL https://adaelon.github.io/understand-book-hub/skills/spaces-lens/SKILL.md \
  --create-dirs -o .agents/skills/spaces-lens/SKILL.md

# Claude Code (.claude 目录)
curl -fsSL https://adaelon.github.io/understand-book-hub/skills/spaces-lens/SKILL.md \
  --create-dirs -o .claude/skills/spaces-lens/SKILL.md
```

挂载后直接在本地 Agent 中提问（例如：*“苏剑林是怎么从 Lion 一路推导出 Muon 的？关键公式里的符号分别代表什么？给出原文出处”*）：
1. Agent 自动按需拉取静态路由 [`spaces-lens/spine.json`](https://adaelon.github.io/understand-book-hub/spaces-lens/spine.json) 与单篇公式透镜 `spaces-lens/articles/<post_id>.json`（每篇仅 **~25 KB**）；
2. 同时自动从 `caojiaolong.github.io/spaces-index/mirror/<post_id>/article.md` 拉取逐字节校验的原始 LaTeX Markdown 核对推导原话，输出双链接精确出处。

### 方式二：给 [`spaces-index`](https://github.com/caojiaolong/spaces-index) 或任意静态阅读页的一行挂载接口（CORS 静态 JSON）

任意前端页面无需后端即可按科学空间文章 ID（如 `10592`、`9675`）按需拉取公式符号表与跨篇前置文章：

```js
// 按文章 ID 拉取预构建公式参数字典、关键停靠点与跨篇关联（单篇 ~15-35 KB）
const lens = await fetch(
  "https://adaelon.github.io/understand-book-hub/spaces-lens/articles/10592.json"
).then((r) => r.json());

console.log(lens.formulas[0].parameters); // 每个符号的 symbol / label / meaning / domain
console.log(lens.related_articles);       // 同系列前后篇与跨章概念依赖文章
```

- 全局目录与 8 条跨篇演进主线：`https://adaelon.github.io/understand-book-hub/spaces-lens/spine.json`
- 4,500 个技术概念路由表：`https://adaelon.github.io/understand-book-hub/spaces-lens/concepts-index.json`
- 单篇导读透镜模板：`https://adaelon.github.io/understand-book-hub/spaces-lens/articles/{post_id}.json`

---

## 📦 离线完全体：`.ubk` 单文件 SQLite 书包（零安装直查 & 桌面端秒出演示页）

如果你需要**断网离线全库 445 万字 `trigram` 毫秒级全文暴搜**、**跨 1.16 万条公式直接跑 SQL JOIN**，或想体验**双击打开书包 + 2 秒生成可交互数学演示页**：

### 1. 从 [Releases](../../releases) 下载预构建 `.ubk` 书包

| 书包文件 | 内容与规模 | 模式与许可说明 |
| --- | --- | --- |
| `spaces-llm-20261208.ubk` (239 MB) | 科学空间：大模型文章合集（495 篇 / 9.24 万节点 / 1.16 万公式） | `full`（原文归苏剑林 `CC BY-NC-ND 2.5 CN`，外挂导读层物理分离） |
| `spaces-llm-20261208-lens.ubk` (53.6 MB) | 科学空间：495 篇纯推理与公式参数骨架包（不含原文） | `lens`（MIT 系统导读元数据层） |
| `performance-hints.ubk` (2.0 MB) | *Performance Hints* (Jeff Dean & Sanjay Ghemawat) | `full` (`Apache-2.0`) |
| `d2l-pytorch.ubk` (20.1 MB) | 《动手学深度学习》（PyTorch 版，7,897 节点） | `full` (`CC-BY-SA-4.0 / Apache-2.0`) |
| `ai-infra-book-complete.ubk` (19.9 MB) | 《深入理解 AI Infra：量化分析与系统设计》 | `full`（公开在线版） |
| `a-survey-of-agent-memory.ubk` (3.9 MB) | *A Survey of Agent Memory in the Second Half* | `full` (arXiv Preprint) |
| `kimik3.ubk` (3.1 MB) | *Kimi K3: Open Frontier Intelligence* | `full` (arXiv Preprint) |
| `understandbook.ubk` (10.6 MB) | 《深入 Understand Book》系统自举导读 | `full` (`MIT`) |
| `understanding-arguments-lens.ubk` (4.1 MB) | *Understanding Arguments* 论证推理骨架 | `lens`（本地 `hydrate` 注入原文） |
| `logic-of-failure-lens.ubk` (1.0 MB) | 《失败的逻辑》复杂系统推理骨架 | `lens`（本地 `hydrate` 注入原文） |

### 2. 本地 Agent 零安装直查 `.ubk`（Python 标准库 `sqlite3`）

挂载 [`skills/ubk-reader/SKILL.md`](skills/ubk-reader/SKILL.md)，或直接使用本仓库零依赖脚本 `scripts/ubk_query.py`：

```bash
# 查看内置 6 步自解释 SQL 导航指南（Agent 首次打开即可自我学会查书）
python scripts/ubk_query.py guide spaces-llm-20261208.ubk

# 查看全书推理脊柱与跨章演进主线
python scripts/ubk_query.py spine spaces-llm-20261208.ubk

# 中英混排 FTS5 trigram 毫秒级全文检索
python scripts/ubk_query.py search spaces-llm-20261208.ubk "Newton-Schulz"

# 跨全书追溯数学公式中的符号定义与证据 LID
python scripts/ubk_query.py formula spaces-llm-20261208.ubk "θ_i"
```

### 3. Windows 桌面端双击打开 `.ubk`（含秒出交互演示页与思考教练）

安装 [Understand Book 本地桌面版 (`UnderstandBookLocalSetup.exe`)](https://github.com/adaelon/understand-book/releases/latest) 后，在资源管理器中**直接双击任意 `.ubk` 文件**即可打开阅读，支持 `deepseek-flash` 等高速模型一键秒出可拖动参数的数学交互演示页与苏格拉底式思考陪练。

---

## 配套 Agent Skills 一览（`skills/`）

| 技能 | 适用场景 |
| --- | --- |
| [`skills/spaces-lens`](skills/spaces-lens/SKILL.md) | **零安装 · 零下载**直连科学空间 495 篇公式参数透镜 + `spaces-index` 校验原文 Markdown。 |
| [`skills/ubk-reader`](skills/ubk-reader/SKILL.md) | 教任何 Coding Agent 用原生只读 SQLite 渐进查阅任意本地 `.ubk` 书包（元数据 → 脊柱 → 公式/概念 → FTS5 → 原文叶子）。 |
| [`skills/book-sparring`](skills/book-sparring/SKILL.md) | **做事挡带书过招陪练**：围绕你的真实架构/实验方案调取书中公式与反例陪练，“给方向锚点、不替你全包代答”。 |

---

## 致谢与版权分层声明

- 科学空间专题原文版权归 **苏剑林** 老师所有（遵循原文声明及 [CC BY-NC-ND 2.5 CN](https://spaces.ac.cn/archives/6508)）；在线校验 Markdown 原文接口致谢并链接至 [`caojiaolong/spaces-index`](https://github.com/caojiaolong/spaces-index)。
- `spaces-lens/` 与 `*-lens.ubk` 中的推理脊柱、公式参数语义字典、关键停靠点与段落论证角色均由 Understand Book 自动预构建生成，作为**独立于原文的外部导读元数据层**按 MIT 协议开放，绝不修改原文或冒充原作者观点；如原作者对任何条目有撤回要求，提交 Issue 后将第一时间同步下架。
