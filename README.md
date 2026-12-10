# Understand Book Hub (`understand-book-hub`)

> **EPUB 是给视网膜排版的，`.ubk` 是给上下文窗口排推理骨架的。**  
> *EPUB is laid out for retinas; `.ubk` is laid out for context windows.*

`understand-book-hub` 是 [Understand Book](https://github.com/adaelon/understand-book) 的公开预构建书包中心与配套 Agent 技能库。每一本书都被预编译为单一的 **`.ubk`（Understand Book Package，`ubk.v1`）** 文件——底层是一个零外部依赖的标准 **SQLite 3 单文件数据库**（`application_id = 0x55424B31` `"UBK1"`）：

- **给任何 Coding Agent 原生啃书（零安装）**：无需启动重型服务，Claude Code、Codex、Cursor、Antigravity 等任何具备 Python 3（内置 `sqlite3`）或 `sqlite3` CLI 的 Agent，打开单文件即可按 **全书推理脊柱 → 跨章公式符号定义 → 论证职能 → 中英混排 FTS5 叶子原文** 毫秒级精准寻址，绝不撑爆上下文窗口。
- **给人类读者伴读（人机同源单文件）**：安装 [Understand Book 本地桌面版](https://github.com/adaelon/understand-book/releases/latest) 后，在 Windows 资源管理器中**直接双击任意 `.ubk` 文件**即可打开阅读，支持秒出交互数学演示页、公式语义悬停与苏格拉底式思考教练。

---

## 1. 公开预构建书包目录（[Releases 下载](../../releases)）

完整机器可读清单与 SHA-256 校验值见 [`catalog.json`](catalog.json)：

| 书包文件 | 内容与规模 | 模式与许可说明 |
| --- | --- | --- |
| `spaces-llm-20261208.ubk` (239 MB) | 科学空间：大模型文章合集（495 篇 / 9.24 万节点 / 1.16 万公式） | `full`（原文归苏剑林 `CC BY-NC-ND 2.5 CN`，外挂导读层物理分离） |
| `spaces-llm-20261208-lens.ubk` (53.6 MB) | 科学空间：495 篇纯推理与公式参数骨架包（不含原文） | `lens`（MIT 系统导读元数据层） |
| `d2l-pytorch.ubk` (20.1 MB) | 《动手学深度学习》（PyTorch 版，7,897 节点） | `full` (`CC-BY-SA-4.0 / Apache-2.0`) |
| `ai-infra-book-complete.ubk` (19.9 MB) | 《深入理解 AI Infra：量化分析与系统设计》 | `full`（公开在线版） |
| `understandbook.ubk` (10.6 MB) | 《深入 Understand Book》系统自举导读 | `full` (`MIT`) |
| `a-survey-of-agent-memory.ubk` (3.9 MB) | *A Survey of Agent Memory in the Second Half* | `full` (arXiv Preprint) |
| `kimik3.ubk` (3.1 MB) | *Kimi K3: Open Frontier Intelligence* | `full` (arXiv Preprint) |
| `performance-hints.ubk` (2.0 MB) | *Performance Hints* (Jeff Dean & Sanjay Ghemawat) | `full` (`Apache-2.0`) |
| `understanding-arguments-lens.ubk` (4.1 MB) | *Understanding Arguments* 论证推理骨架 | `lens`（本地 `hydrate` 注入原文） |
| `logic-of-failure-lens.ubk` (1.0 MB) | 《失败的逻辑》复杂系统推理骨架 | `lens`（本地 `hydrate` 注入原文） |
| `quickstart-demo.ubk` (0.18 MB) | 《让每一次理解都有出处》（Quickstart Demo） | `full` (`MIT`) |

---

## 2. 30 秒零安装 Agent 直查

### 2.1 下载并校验书包

从 [Releases](../../releases) 下载 `.ubk` 文件，或使用零依赖脚本拉取并自动校验 SHA-256：

```bash
python scripts/ubk_query.py download performance-hints --out-dir .books
```

### 2.2 零依赖命令行 / Agent 查询

`scripts/ubk_query.py` 仅使用 Python 3 标准库，跨 Windows / macOS / Linux 开箱即用：

```bash
# 1. 查看书包身份、许可与规模统计
python scripts/ubk_query.py info .books/performance-hints.ubk

# 2. 查看内置自解释 SQL 说明书（Agent 首次接触自学习入口）
python scripts/ubk_query.py guide .books/performance-hints.ubk

# 3. 先看全书推理脊柱与贯穿主线，再下钻章节
python scripts/ubk_query.py spine .books/performance-hints.ubk

# 4. 中英混排全文检索（底层 FTS5 trigram 索引，兼容 1-2 字中文短词与长短语）
python scripts/ubk_query.py search .books/performance-hints.ubk "InlinedVector"

# 5. 跨全书追溯数学公式中的符号定义、物理量纲与证据段落 LID
python scripts/ubk_query.py formula .books/spaces-llm-20261208.ubk "θ_i"

# 6. 按 LID 精确读取原文叶子或展开小节子节点
python scripts/ubk_query.py read .books/performance-hints.ubk 1.2
```

甚至不需要本仓库脚本——任何环境一行标准 SQL 即可让 Agent 自我学会查书：

```sql
SELECT step, intent, sql_query, notes FROM agent_guide ORDER BY step;
```

---

## 3. 配套 Agent Skills（`skills/`）

将 `skills/` 下的技能目录复制到 `.agents/skills/` 或 `.claude/skills/` 即可挂载：

| 技能 | 作用 |
| --- | --- |
| [`skills/ubk-reader`](skills/ubk-reader/SKILL.md) | 教通用 Coding Agent 按“元数据 → 推理脊柱 → 符号/概念 → FTS5 全文 → 叶子原文（附 `book_id#lid` 引注）”渐进查阅 `.ubk`，并在检测到 Understand Book `book` MCP 时自动协同。 |
| [`skills/book-sparring`](skills/book-sparring/SKILL.md) | **做事挡（Action Gear）带书过招陪练**：围绕真实技术选型、架构假设或推文暴论调取书中公式、机制与深反例陪你过招——严守 4 个工作记忆槽位，“给方向锚点、不替你全包代答”。 |

---

## 4. `.ubk`（`ubk.v1`）内部表结构速览

| 层级 | 表名 | 说明 |
| --- | --- | --- |
| **Layer 1：Agent 原生查询层** | `agent_guide` | 6 步自解释 SQL 导航指南 |
| | `book_meta` | `book_id`、`title`、`package_mode`(`full`\|`lens`)、`license`、`source_sha256` 与统计计数 |
| | `structure_spine` / `structure_throughlines` / `structure_key_stops` | 全书推理脊柱、跨章主线与关键定义/公式/转折停靠点 |
| | `formulas` / `formula_parameters` | 公式整体含义及每个参数符号的定义、定义域与证据 `LID` |
| | `discourse` | 段落局部论证职能（`local_function`）与修辞动作（`rhetorical_move`） |
| | `concepts` / `concept_edges` | 实体、概念、核心断言及跨章语义边 |
| | `nodes` / `nodes_fts` | 全书 `LID` 树（仅叶子存原文切片，拒绝层级重复膨胀）与 `fts5(trigram)` 索引 |
| **Layer 2：无损权威产物层** | `ubk_files` | `zlib` 压缩的 `base.json`、旁路语义构件与内嵌图像，保证与 Understand Book 目录格式逐字节无损往返 |

---

## 5. 版权分层：`Full` 全文包 vs `Lens` 骨架包

- **`full` 全文包**：收录明确开放许可或公开技术材料，原文层（`nodes`）与系统预构建导读层（`structure_*` / `formulas` / `discourse`）物理分离，下载即读。
- **`lens` 骨架包（无原文透镜）**：仅分发 Understand Book 预构建生成的**推理结构、公式参数语义、论述关系及段落 SHA-256 指纹**（`source.txt`、`nodes.text` 与原书图片全部剥离）。读者可使用本地合法持有的规范 `source.txt` 一键校验注水：`read-tools hydrate <book-lens.ubk> <local-source.txt>`。
